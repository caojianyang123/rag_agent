import asyncio
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from pathlib import Path
from ..schemas import DocumentUploadResponse
from ...database import crud
from ...database.connection import get_db_async
from ...rag.document_loader import add_documents_to_vector_store
from ...config.settings import settings
from .auth import get_current_user
from ...database.models import User

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    allowed_extensions = [".txt", ".md", ".pdf"]
    file_ext = Path(file.filename).suffix.lower()

    if file_ext not in allowed_extensions:
        raise HTTPException(status_code=400, detail=f"Unsupported file type. Allowed: {allowed_extensions}")

    file_path = settings.docs_path / file.filename
    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    try:
        chunk_count = await asyncio.to_thread(add_documents_to_vector_store, str(file_path), current_user.id)
        
        async for db in get_db_async():
            document = await asyncio.to_thread(crud.create_document, db, current_user.id, file.filename, str(file_path), chunk_count)

            return {
                "id": document.id,
                "filename": document.filename,
                "chunk_count": chunk_count,
                "message": f"Document uploaded and indexed successfully. {chunk_count} chunks created.",
            }
    except Exception as e:
        file_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"Failed to process document: {str(e)}")


@router.get("/")
async def get_documents(
    current_user: User = Depends(get_current_user),
):
    async for db in get_db_async():
        documents = await asyncio.to_thread(crud.get_documents, db, current_user.id)
        return [{"id": d.id, "filename": d.filename, "created_at": d.created_at} for d in documents]