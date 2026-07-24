import os, subprocess
from openai import OpenAI

result = subprocess.run(
    ["powershell", "-Command", "[System.Environment]::GetEnvironmentVariable('DASHSCOPE_API_KEY', 'User')"],
    capture_output=True, text=True
)
key = result.stdout.strip()
client = OpenAI(api_key=key, base_url="https://dashscope.aliyuncs.com/compatible-mode/v1")

tools = [{
    "type": "function",
    "function": {
        "name": "knowledge_search",
        "description": "从企业知识库中检索相关文档信息",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "检索查询内容"}
            },
            "required": ["query"]
        }
    }
}]

# Test 1: qwen3.7-max
print("=== Testing qwen3.7-max ===")
try:
    resp = client.chat.completions.create(
        model="qwen3.7-max",
        messages=[{"role": "system", "content": "你是问答助手，必须先调用knowledge_search工具"}, {"role": "user", "content": "有哪些鞋子产品？"}],
        tools=tools,
    )
    msg = resp.choices[0].message
    print(f"  content: {msg.content}")
    print(f"  tool_calls: {msg.tool_calls}")
except Exception as e:
    print(f"  Error: {e}")

# Test 2: qwen-plus
print("\n=== Testing qwen-plus ===")
try:
    resp = client.chat.completions.create(
        model="qwen-plus",
        messages=[{"role": "system", "content": "你是问答助手，必须先调用knowledge_search工具"}, {"role": "user", "content": "有哪些鞋子产品？"}],
        tools=tools,
    )
    msg = resp.choices[0].message
    print(f"  content: {msg.content}")
    print(f"  tool_calls: {msg.tool_calls}")
except Exception as e:
    print(f"  Error: {e}")
