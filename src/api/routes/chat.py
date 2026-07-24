import asyncio
import logging
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from ..schemas import ChatRequest
from ...database import crud
from ...database.connection import get_db_async
from ...agent.qa_agent import create_qa_agent, generate_response_async, generate_response_stream, init_mcp, shutdown_mcp
from .auth import get_current_user
from ...database.models import User

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])

agent_executor = None


@router.on_event("startup")
async def startup_event():
    global agent_executor
    logger.info("Initializing MCP tools...")
    await init_mcp()
    agent_executor = create_qa_agent()
    logger.info("Agent created with built-in tools")


@router.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down MCP...")
    await shutdown_mcp()


@router.post("/stream")
async def chat_stream(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
):
    full_response = []
    conversation_id = None

    async def generate():
        nonlocal conversation_id

        try:
            async for db in get_db_async():
                if request.conversation_id:
                    conversation = await asyncio.to_thread(crud.get_conversation, db, request.conversation_id, current_user.id)
                    if not conversation:
                        raise HTTPException(status_code=404, detail="Conversation not found")
                    conversation_id = request.conversation_id
                else:
                    conversation = await asyncio.to_thread(crud.create_conversation, db, current_user.id, request.query[:50])
                    conversation_id = conversation.id

                await asyncio.to_thread(crud.create_message, db, conversation_id, "user", request.query)

            async for chunk in generate_response_stream(
                agent_executor,
                request.query,
                request.chat_history or [],
            ):
                full_response.append(chunk)
                yield f"data: {chunk}\n\n"

            yield "data: [DONE]\n\n"

            if conversation_id:
                async for db in get_db_async():
                    await asyncio.to_thread(crud.create_message, db, conversation_id, "assistant", "".join(full_response))

        except Exception as e:
            yield f"data: Error: {str(e)}\n\n"
            yield "data: [DONE]\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")


@router.get("/conversations")
async def get_conversations(
    current_user: User = Depends(get_current_user),
):
    async for db in get_db_async():
        conversations = await asyncio.to_thread(crud.get_conversations, db, current_user.id)
        return [{"id": c.id, "title": c.title, "created_at": c.created_at} for c in conversations]


@router.get("/conversations/{conversation_id}")
async def get_conversation(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
):
    async for db in get_db_async():
        conversation = await asyncio.to_thread(crud.get_conversation, db, conversation_id, current_user.id)
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")

        messages = await asyncio.to_thread(crud.get_messages, db, conversation_id)
        return {
            "id": conversation.id,
            "title": conversation.title,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
        }


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
):
    async for db in get_db_async():
        deleted = await asyncio.to_thread(crud.delete_conversation, db, conversation_id, current_user.id)
        if not deleted:
            raise HTTPException(status_code=404, detail="Conversation not found")
        return {"message": "Conversation deleted successfully"}
