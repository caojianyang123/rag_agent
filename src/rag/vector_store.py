from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from ..config.settings import settings


def get_vector_store():
    embeddings = OpenAIEmbeddings(
        model=settings.EMBEDDING_MODEL,
        api_key=settings.DASHSCOPE_API_KEY,
        base_url=settings.DASHSCOPE_BASE_URL,
        check_embedding_ctx_length=False,
    )
    return Chroma(
        persist_directory=str(settings.chroma_path),
        embedding_function=embeddings,
    )