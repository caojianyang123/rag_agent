from pathlib import Path
from langchain_community.document_loaders import TextLoader, UnstructuredMarkdownLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from .vector_store import get_vector_store


def load_document(file_path: str):
    path = Path(file_path)
    ext = path.suffix.lower()

    if ext == ".txt":
        loader = TextLoader(str(path), encoding="utf-8")
    elif ext == ".md":
        loader = UnstructuredMarkdownLoader(str(path))
    elif ext == ".pdf":
        loader = PyPDFLoader(str(path))
    else:
        raise ValueError(f"Unsupported file type: {ext}")

    documents = loader.load()
    return documents


def split_documents(documents, chunk_size=500, chunk_overlap=50):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
    )
    chunks = text_splitter.split_documents(documents)
    return chunks


def add_documents_to_vector_store(file_path: str, user_id: int = 0):
    documents = load_document(file_path)
    chunks = split_documents(documents)

    for chunk in chunks:
        chunk.metadata["user_id"] = user_id
        chunk.metadata["source"] = file_path

    vector_store = get_vector_store()
    vector_store.add_documents(chunks)

    return len(chunks)