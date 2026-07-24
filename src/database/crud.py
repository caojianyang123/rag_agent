from sqlalchemy import select, update, delete
from .models import User, Conversation, Message, Document, Tool
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def create_user(db, username: str, email: str, password: str):
    hashed_password = pwd_context.hash(password)
    user = User(username=username, email=email, hashed_password=hashed_password)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_user_by_username(db, username: str):
    result = db.execute(select(User).filter(User.username == username))
    return result.scalar_one_or_none()


def get_user_by_email(db, email: str):
    result = db.execute(select(User).filter(User.email == email))
    return result.scalar_one_or_none()


def verify_password(plain_password: str, hashed_password: str):
    return pwd_context.verify(plain_password, hashed_password)


def create_conversation(db, user_id: int, title: str):
    conversation = Conversation(user_id=user_id, title=title)
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation


def get_conversations(db, user_id: int):
    result = db.execute(
        select(Conversation).filter(Conversation.user_id == user_id).order_by(Conversation.created_at.desc())
    )
    return result.scalars().all()


def get_conversation(db, conversation_id: int, user_id: int):
    result = db.execute(
        select(Conversation).filter(Conversation.id == conversation_id, Conversation.user_id == user_id)
    )
    return result.scalar_one_or_none()


def create_message(db, conversation_id: int, role: str, content: str):
    message = Message(conversation_id=conversation_id, role=role, content=content)
    db.add(message)
    db.commit()
    db.refresh(message)
    return message


def get_messages(db, conversation_id: int):
    result = db.execute(
        select(Message).filter(Message.conversation_id == conversation_id).order_by(Message.created_at.asc())
    )
    return result.scalars().all()


def create_document(db, user_id: int, filename: str, file_path: str, chunk_count: int = 0):
    document = Document(user_id=user_id, filename=filename, file_path=file_path, chunk_count=chunk_count)
    db.add(document)
    db.commit()
    db.refresh(document)
    return document


def get_documents(db, user_id: int):
    result = db.execute(
        select(Document).filter(Document.user_id == user_id).order_by(Document.created_at.desc())
    )
    return result.scalars().all()


def create_tool(db, name: str, description: str, tool_type: str, config: str):
    tool = Tool(name=name, description=description, tool_type=tool_type, config=config)
    db.add(tool)
    db.commit()
    db.refresh(tool)
    return tool


def get_tools(db, enabled_only: bool = True):
    query = select(Tool)
    if enabled_only:
        query = query.filter(Tool.enabled == 1)
    result = db.execute(query)
    return result.scalars().all()


def get_tool(db, name: str):
    result = db.execute(select(Tool).filter(Tool.name == name))
    return result.scalar_one_or_none()


def update_tool_status(db, name: str, enabled: bool):
    db.execute(
        update(Tool).filter(Tool.name == name).values(enabled=1 if enabled else 0)
    )
    db.commit()


def delete_tool(db, name: str):
    db.execute(delete(Tool).filter(Tool.name == name))
    db.commit()


def delete_conversation(db, conversation_id: int, user_id: int):
    """Delete a conversation and all its messages (only if it belongs to the user)."""
    conversation = db.execute(
        select(Conversation).filter(Conversation.id == conversation_id, Conversation.user_id == user_id)
    ).scalar_one_or_none()
    if not conversation:
        return None
    # Delete all messages in this conversation
    db.execute(delete(Message).filter(Message.conversation_id == conversation_id))
    # Delete the conversation itself
    db.execute(delete(Conversation).filter(Conversation.id == conversation_id))
    db.commit()
    return conversation