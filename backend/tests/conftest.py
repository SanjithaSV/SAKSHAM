import base64
import os
from pathlib import Path

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.database import Base, get_db
from app.intelligence.rag import ingest_curated_legal_knowledge
from app.main import app
from app.seed_demo import seed_demonstration_data


@pytest.fixture(autouse=True)
def ephemeral_encryption_and_isolated_db(tmp_path: Path, monkeypatch):
    """
    Provides every test with:
    1. A dynamically generated 32-byte AES-256-GCM key (never hardcoded).
    2. An isolated temporary local storage directory.
    3. An isolated temporary SQLite database override so tests never pollute saksham.db.
    """
    ephemeral_key = base64.urlsafe_b64encode(os.urandom(32)).decode("ascii")
    monkeypatch.setattr(settings, "document_encryption_key", ephemeral_key)
    monkeypatch.setattr(settings, "document_encryption_key_id", "test-k1")
    monkeypatch.setattr(settings, "storage_backend", "local")

    storage_dir = tmp_path / "ephemeral_private_storage"
    storage_dir.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(settings, "local_storage_path", str(storage_dir))

    db_file = tmp_path / "ephemeral_saksham.db"
    test_engine = create_engine(
        f"sqlite:///{db_file.as_posix()}",
        connect_args={"check_same_thread": False},
        future=True,
    )
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine, future=True)
    Base.metadata.create_all(bind=test_engine)

    db = TestingSession()
    try:
        ingest_curated_legal_knowledge(db)
        seed_demonstration_data(db)
    finally:
        db.close()

    def _override_get_db():
        s = TestingSession()
        try:
            yield s
        finally:
            s.close()

    app.dependency_overrides[get_db] = _override_get_db
    yield {
        "engine": test_engine,
        "Session": TestingSession,
        "db_file": db_file,
        "storage_dir": storage_dir,
    }
    app.dependency_overrides.clear()
    test_engine.dispose()
