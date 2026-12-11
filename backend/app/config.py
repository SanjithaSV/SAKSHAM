from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    app_env: str = "development"
    app_name: str = "SAKSHAM"
    secret_key: str = "saksham-dev-only-secret-key-replace-in-production-64chars-min-2026"
    access_token_expire_minutes: int = 480
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173"

    # Database (PostgreSQL + pgvector in prod; SQLite local fallback in dev)
    database_url: str = f"sqlite:///{(BASE_DIR / 'saksham.db').as_posix()}"
    enable_pgvector: bool = False
    pgvector_dimensions: int = 0  # 0 = derive from active EmbeddingDescriptor in Phase 2B.1
    auto_create_schema_on_startup: bool = True  # Set False in PostgreSQL/prod so Alembic governs all DDL

    # Secure Document Storage & Encryption at Rest (AES-256-GCM)
    storage_backend: str = "local"
    local_storage_path: str = str((BASE_DIR.parent / "storage" / "documents").resolve())
    document_encryption_key: str = ""
    document_encryption_key_id: str = "k1"
    s3_endpoint_url: str = ""
    s3_bucket_name: str = "saksham-private-documents"
    s3_access_key_id: str = ""
    s3_secret_access_key: str = ""
    s3_region: str = "ap-south-1"

    # Background Tasks
    task_dispatch_mode: str = "inline"
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/1"

    # Modular AI Orchestration
    ai_provider: str = "demo"  # demo | openai | compatible
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    openai_embedding_model: str = "text-embedding-3-small"
    compatible_llm_base_url: str = "http://localhost:11434/v1"
    compatible_llm_api_key: str = ""
    compatible_llm_model: str = "llama3.1:8b"
    compatible_embedding_model: str = ""

    # Legal NLP Adapters
    legal_nlp_provider: str = "heuristic"  # heuristic | opennyai | inlegalbert
    opennyai_endpoint_url: str = ""
    inlegalbert_endpoint_url: str = ""

    model_config = SettingsConfigDict(
        env_file=(str(BASE_DIR.parent / ".env"), str(BASE_DIR / ".env")),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
