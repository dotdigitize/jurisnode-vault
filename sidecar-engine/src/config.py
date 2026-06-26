from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    root_model: str = "deepseek-r1:14b"
    worker_model: str = "llama3.1:8b"
    embed_model: str = "nomic-embed-text"
    ollama_base_url: str = "http://localhost:11434"
    backend_host: str = "127.0.0.1"
    backend_port: int = 8080
    database_path: Path = Field(default=Path("sidecar-engine/data/jurisnode.sqlite3"))
    chunk_size: int = 900
    chunk_overlap: int = 150

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
