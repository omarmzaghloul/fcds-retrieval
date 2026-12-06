from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    pdf_path: Path
    markdown_path: Path
    start_page: int
    end_page: int

    gemini_api_key: SecretStr
    gemini_model: str

    embedding_model: str

    qdrant_path: Path
    qdrant_collection: str

    top_k: int

    database_path: Path

    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:3b"


def get_settings() -> Settings:
    return Settings()