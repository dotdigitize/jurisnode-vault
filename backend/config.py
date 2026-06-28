from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent


def _env(name: str, default: str) -> str:
    return os.getenv(name, default).strip() or default


@dataclass
class Settings:
    app_name: str = "JurisNode Vault"
    database_path: Path = Path(_env("DATABASE_PATH", str(ROOT_DIR / "data" / "jurisnode_vault.db")))
    sample_documents_dir: Path = Path(
        _env("SAMPLE_DOCUMENTS_DIR", str(ROOT_DIR / "sample_documents"))
    )
    ollama_base_url: str = _env("OLLAMA_BASE_URL", "http://localhost:11434")
    chat_model: str = _env("CHAT_MODEL", "gemma4:e4b")
    worker_model: str = _env("WORKER_MODEL", "gemma4:e2b")
    embed_model: str = _env("EMBED_MODEL", "embeddinggemma:latest")
    allow_external_apis: bool = _env("ALLOW_EXTERNAL_APIS", "false").lower() == "true"
    default_case_id: str = _env("DEFAULT_CASE_ID", "demo-case")
    max_context_chunks: int = int(_env("MAX_CONTEXT_CHUNKS", "5"))


settings = Settings()
