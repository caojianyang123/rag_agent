import asyncio
from fastapi import APIRouter, Depends, HTTPException
from ..schemas import ToolSchema, ToolCreate
from ...database import crud
from ...database.connection import get_db_async
from .auth import get_current_user
from ...database.models import User

router = APIRouter(prefix="/tools", tags=["tools"])


@router.get("/", response_model=list[ToolSchema])
async def get_tools(
    current_user: User = Depends(get_current_user),
):
    async for db in get_db_async():
        tools = await asyncio.to_thread(crud.get_tools, db)
        return [{"name": t.name, "description": t.description, "tool_type": t.tool_type, "config": t.config} for t in tools]


@router.post("/", response_model=ToolSchema)
async def create_tool(
    tool: ToolCreate,
    current_user: User = Depends(get_current_user),
):
    async for db in get_db_async():
        existing_tool = await asyncio.to_thread(crud.get_tool, db, tool.name)
        if existing_tool:
            raise HTTPException(status_code=400, detail="Tool already exists")

        new_tool = await asyncio.to_thread(crud.create_tool, db, tool.name, tool.description, tool.tool_type, tool.config)
        return {"name": new_tool.name, "description": new_tool.description, "tool_type": new_tool.tool_type, "config": new_tool.config}


@router.put("/{tool_name}/status")
async def update_tool_status(
    tool_name: str,
    enabled: bool,
    current_user: User = Depends(get_current_user),
):
    async for db in get_db_async():
        tool = await asyncio.to_thread(crud.get_tool, db, tool_name)
        if not tool:
            raise HTTPException(status_code=404, detail="Tool not found")

        await asyncio.to_thread(crud.update_tool_status, db, tool_name, enabled)
        return {"message": f"Tool {tool_name} {'enabled' if enabled else 'disabled'}"}


@router.delete("/{tool_name}")
async def delete_tool(
    tool_name: str,
    current_user: User = Depends(get_current_user),
):
    async for db in get_db_async():
        tool = await asyncio.to_thread(crud.get_tool, db, tool_name)
        if not tool:
            raise HTTPException(status_code=404, detail="Tool not found")

        await asyncio.to_thread(crud.delete_tool, db, tool_name)
        return {"message": f"Tool {tool_name} deleted"}