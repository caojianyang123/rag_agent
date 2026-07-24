from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict


class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str


class ChatRequest(BaseModel):
    query: str
    conversation_id: Optional[int] = None
    chat_history: Optional[List[Dict[str, str]]] = None


class DocumentUploadResponse(BaseModel):
    id: int
    filename: str
    chunk_count: int
    message: str


class ToolSchema(BaseModel):
    name: str
    description: str
    tool_type: str
    config: Optional[str] = None


class ToolCreate(BaseModel):
    name: str
    description: str
    tool_type: str
    config: Optional[str] = "{}"