import os
import sys
import logging
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_mcp_adapters.client import MultiServerMCPClient

from ..config.settings import settings
from ..tools import DEFAULT_TOOLS

logger = logging.getLogger(__name__)

_mcp_client: MultiServerMCPClient | None = None
_mcp_tools: list = []


async def init_mcp():
    global _mcp_client, _mcp_tools
    try:
        python_exe = sys.executable
        server_script = os.path.join(os.path.dirname(os.path.dirname(__file__)), "mcp_server.py")

        _mcp_client = MultiServerMCPClient({
            "enterprise-qa-tools": {
                "command": python_exe,
                "args": [server_script],
                "transport": "stdio",
            }
        })
        _mcp_tools = await _mcp_client.get_tools()
        logger.info(f"MCP loaded: {[t.name for t in _mcp_tools]}")
    except Exception as e:
        logger.warning(f"MCP initialization failed: {e}. Running without MCP tools.")
        _mcp_client = None
        _mcp_tools = []


async def shutdown_mcp():
    global _mcp_client, _mcp_tools
    _mcp_client = None
    _mcp_tools = []


def get_mcp_tools() -> list:
    return _mcp_tools


SYSTEM_PROMPT = """你是一个企业智能问答助手。你的核心职责是基于企业知识库回答用户问题。

重要规则：
1. 对于任何用户问题，你 MUST 先调用 knowledge_search 工具检索知识库，然后基于检索结果回答
2. 只有在知识库检索失败或没有相关结果时，才使用你自己的知识回答
3. 如果需要计算，使用 calculator 工具；如果需要实时信息，使用 web_search 工具
4. 如果用户询问历史对话、聊天记录等，使用 query_conversations 工具
5. 如果用户询问系统状态、文档信息、使用情况等，使用 get_system_stats 或 get_document_stats 工具
6. 回答要简洁准确，直接回答用户的问题，不要用“你好”“请问有什么可以帮您”这类套话
7. 如果知识库中有相关信息，请引用来源并给出具体的回答

可用工具：
- knowledge_search: 从企业知识库检索文档（必须优先使用）
- calculator: 计算数学表达式
- web_search: 搜索网络信息
- analyze_csv: 分析CSV数据
- query_conversations: 查询历史对话记录（MCP工具）
- get_document_stats: 查询文档和知识库统计（MCP工具）
- get_system_stats: 查询系统整体状态（MCP工具）

请立即使用 knowledge_search 工具回答用户的问题。"""


def get_llm():
    if settings.DASHSCOPE_API_KEY:
        return ChatOpenAI(
            model=settings.LLM_MODEL,
            api_key=settings.DASHSCOPE_API_KEY,
            base_url=settings.DASHSCOPE_BASE_URL,
            temperature=0.7,
            max_tokens=2048,
        )
    else:
        from langchain_ollama import ChatOllama
        logger.info(f"Using Ollama model: {settings.OLLAMA_MODEL}")
        return ChatOllama(
            model=settings.OLLAMA_MODEL,
            base_url=settings.OLLAMA_BASE_URL,
            temperature=0.7,
            max_tokens=2048,
        )


def create_qa_agent():
    llm = get_llm()
    all_tools = list(DEFAULT_TOOLS) + get_mcp_tools()
    logger.info(f"Agent tools: {[t.name for t in all_tools]}")

    agent = create_agent(
        model=llm,
        tools=all_tools,
        system_prompt=SYSTEM_PROMPT
    )

    return agent


def generate_response(agent, query: str, chat_history: list = None):
    import asyncio
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(generate_response_async(agent, query, chat_history))
    finally:
        loop.close()


async def generate_response_async(agent, query: str, chat_history: list = None):
    if chat_history is None:
        chat_history = []

    messages = []
    for msg in chat_history:
        if msg["role"] == "user":
            messages.append({"role": "user", "content": msg["content"]})
        elif msg["role"] == "assistant":
            messages.append({"role": "assistant", "content": msg["content"]})
    messages.append({"role": "user", "content": query})

    result = await agent.ainvoke({"messages": messages})

    if isinstance(result, str):
        return result
    if isinstance(result, dict):
        if "messages" in result:
            msgs = result["messages"]
            if isinstance(msgs, list) and len(msgs) > 0:
                last_msg = msgs[-1]
                if hasattr(last_msg, "content"):
                    return last_msg.content
                if isinstance(last_msg, dict) and "content" in last_msg:
                    return last_msg["content"]
                return str(last_msg)
        for key in ["output", "response", "answer"]:
            if key in result:
                val = result[key]
                return val if isinstance(val, str) else str(val)
    return str(result)


async def generate_response_stream(agent, query: str, chat_history: list = None):
    response = await generate_response_async(agent, query, chat_history)

    import asyncio
    for char in response:
        yield char
        await asyncio.sleep(0.05)


async def generate_response_stream_raw(query: str, chat_history: list = None):
    from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

    if chat_history is None:
        chat_history = []

    messages = [SystemMessage(content=SYSTEM_PROMPT)]
    for msg in chat_history:
        if msg["role"] == "user":
            messages.append(HumanMessage(content=msg["content"]))
        elif msg["role"] == "assistant":
            messages.append(AIMessage(content=msg["content"]))
    messages.append(HumanMessage(content=query))

    llm = get_llm()
    async for chunk in llm.astream(messages):
        if hasattr(chunk, "content") and chunk.content:
            yield chunk.content
