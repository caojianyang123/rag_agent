"""
MCP Server for Enterprise QA System.
Provides database query tools via the Model Context Protocol.
Run as a subprocess by the Agent via langchain-mcp-adapters.
"""

import os
import sys
import json
from mcp.server.fastmcp import FastMCP

# Ensure the project root is on sys.path so we can import settings
_project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from src.config.settings import settings

# ── Database helper ──────────────────────────────────────────────
from sqlalchemy import create_engine, text

# Use the same DATABASE_URL as the main app
_engine = create_engine(settings.DATABASE_URL, echo=False)


def _query(sql: str, params: dict | None = None) -> list[dict]:
    """Execute a read-only SQL query and return rows as dicts."""
    with _engine.connect() as conn:
        result = conn.execute(text(sql), params or {})
        columns = list(result.keys())
        return [dict(zip(columns, row)) for row in result.fetchall()]


# ── MCP Server ───────────────────────────────────────────────────
mcp = FastMCP("enterprise-qa-tools")


@mcp.tool()
def query_conversations(keyword: str = "", limit: int = 10) -> str:
    """
    Search conversation history in the database.
    Use this when the user asks about past conversations, chat history,
    or wants to find previously discussed topics.

    Args:
        keyword: Search keyword to filter conversation titles (empty = return all)
        limit: Maximum number of results (default 10)
    """
    try:
        if keyword:
            rows = _query(
                "SELECT c.id, c.title, c.created_at, COUNT(m.id) AS msg_count "
                "FROM conversations c LEFT JOIN messages m ON m.conversation_id = c.id "
                "WHERE c.title LIKE :kw "
                "GROUP BY c.id ORDER BY c.created_at DESC LIMIT :limit",
                {"kw": f"%{keyword}%", "limit": limit},
            )
        else:
            rows = _query(
                "SELECT c.id, c.title, c.created_at, COUNT(m.id) AS msg_count "
                "FROM conversations c LEFT JOIN messages m ON m.conversation_id = c.id "
                "GROUP BY c.id ORDER BY c.created_at DESC LIMIT :limit",
                {"limit": limit},
            )
        if not rows:
            return "没有找到相关对话记录。"
        # Convert datetime to string for JSON
        for r in rows:
            if r.get("created_at"):
                r["created_at"] = str(r["created_at"])
        return json.dumps(rows, ensure_ascii=False, indent=2)
    except Exception as e:
        return f"查询对话记录失败: {e}"


@mcp.tool()
def get_document_stats() -> str:
    """
    Get statistics about uploaded documents in the knowledge base.
    Use this when the user asks about their documents, uploaded files,
    or knowledge base status.
    """
    try:
        docs = _query(
            "SELECT d.id, d.filename, d.chunk_count, d.created_at "
            "FROM documents d ORDER BY d.created_at DESC LIMIT 50"
        )
        total = _query("SELECT COUNT(*) AS cnt FROM documents")[0]["cnt"]
        total_chunks = _query("SELECT COALESCE(SUM(chunk_count),0) AS cnt FROM documents")[0]["cnt"]

        for d in docs:
            if d.get("created_at"):
                d["created_at"] = str(d["created_at"])

        return json.dumps({
            "total_documents": total,
            "total_chunks": total_chunks,
            "documents": docs,
        }, ensure_ascii=False, indent=2)
    except Exception as e:
        return f"查询文档统计失败: {e}"


@mcp.tool()
def get_system_stats() -> str:
    """
    Get overall system statistics including user count, conversation count,
    message count, and document count.
    Use this when the user asks about system status or usage overview.
    """
    try:
        stats = {}
        stats["total_users"] = _query("SELECT COUNT(*) AS cnt FROM users")[0]["cnt"]
        stats["total_conversations"] = _query("SELECT COUNT(*) AS cnt FROM conversations")[0]["cnt"]
        stats["total_messages"] = _query("SELECT COUNT(*) AS cnt FROM messages")[0]["cnt"]
        stats["total_documents"] = _query("SELECT COUNT(*) AS cnt FROM documents")[0]["cnt"]
        stats["total_chunks"] = _query("SELECT COALESCE(SUM(chunk_count),0) AS cnt FROM documents")[0]["cnt"]
        stats["llm_model"] = settings.LLM_MODEL
        stats["embedding_model"] = settings.EMBEDDING_MODEL
        return json.dumps(stats, ensure_ascii=False, indent=2)
    except Exception as e:
        return f"查询系统统计失败: {e}"


if __name__ == "__main__":
    mcp.run()
