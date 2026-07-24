from langchain.tools import tool
from ..rag.vector_store import get_vector_store


@tool
def knowledge_search(query: str) -> str:
    """
    从企业知识库中检索相关文档信息。当用户询问与企业文档、知识库相关的问题时使用此工具。
    Args:
        query: 检索查询内容
    Returns:
        相关的知识库文档片段
    """
    try:
        vector_store = get_vector_store()
        results = vector_store.similarity_search(query, k=3)
        if not results:
            return "知识库中没有找到相关信息。"
        
        output_parts = []
        for i, doc in enumerate(results, 1):
            source = doc.metadata.get("source", "未知来源")
            output_parts.append(f"[{i}] 来源: {source}\n内容: {doc.page_content}")
        
        return "\n\n".join(output_parts)
    except Exception as e:
        return f"知识库检索失败: {str(e)}"
