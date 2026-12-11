from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, SessionLocal, engine
from app.intelligence.providers import EmbeddingProvider, get_llm_provider
from app.intelligence.rag import ingest_curated_legal_knowledge
from app.migrate_encryption import migrate_legacy_unencrypted_records
import app.models  # noqa: F401
from app.routers import (
    auth,
    cases_and_workspace,
    documents,
    lawyers_and_consent,
    public_knowledge,
)
from app.seed_demo import seed_demonstration_data
from app.storage import describe_storage_security_mode


@asynccontextmanager
async def lifespan(_app: FastAPI):
    if settings.auto_create_schema_on_startup and settings.database_url.startswith("sqlite"):
        Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        ingest_curated_legal_knowledge(db)
        seed_demonstration_data(db)
        migrate_legacy_unencrypted_records(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="SAKSHAM — AI-Assisted Legal Empowerment & Case Management API",
    description=(
        "Unified legal empowerment, evidence intelligence, and revocable-consent case management "
        "infrastructure for women and advocates in India (initial regional implementation: Karnataka)."
    ),
    version="1.0.1",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/v1/health", tags=["System Status"])
def health_check():
    llm = get_llm_provider()
    emb = EmbeddingProvider().describe_active_space()
    storage_info = describe_storage_security_mode()
    return {
        "status": "ok",
        "application": settings.app_name,
        "environment": settings.app_env,
        "ai_provider": llm.provider_name,
        "ai_is_demo_mode": llm.is_demo_mode,
        "embedding_space": {
            "provider": emb.provider,
            "model": emb.model,
            "dimensions": emb.dimensions,
        },
        "legal_nlp_provider": "heuristic-regex-ner-v1.1",
        "storage_backend": storage_info["storage_backend"],
        "storage_security": storage_info,
        "initial_jurisdiction": "India / Karnataka",
    }


app.include_router(auth.router, prefix="/api/v1")
app.include_router(public_knowledge.router, prefix="/api/v1")
app.include_router(documents.router, prefix="/api/v1")
app.include_router(lawyers_and_consent.router, prefix="/api/v1")
app.include_router(cases_and_workspace.router, prefix="/api/v1")
