from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    DATABASE_URL: str

    # 阿里云百炼平台
    DASHSCOPE_API_KEY: str = ""
    DASHSCOPE_BASE_URL: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    LLM_MODEL: str = "qwen3.7-max"
    EMBEDDING_MODEL: str = "text-embedding-v4"

    # Ollama (备用)
    OLLAMA_MODEL: str = "qwen2.5:1.5b"
    OLLAMA_BASE_URL: str = "http://localhost:11434"

    CHROMA_DB_PATH: str = "./data/chroma"
    DOCS_PATH: str = "./data/docs"

    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    PORT: int = 8000

    class Config:
        env_file = ".env"

    @property
    def chroma_path(self):
        return Path(self.CHROMA_DB_PATH).resolve()

    @property
    def docs_path(self):
        return Path(self.DOCS_PATH).resolve()


settings = Settings()

settings.chroma_path.mkdir(parents=True, exist_ok=True)
settings.docs_path.mkdir(parents=True, exist_ok=True)