"""Initial SAKSHAM 24-entity relational schema with pgvector awareness.

Revision ID: 0001_initial_saksham
Revises:
Create Date: 2026-12-10
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

from app.config import settings
from app.database import Base
import app.models  # noqa: F401

revision: str = "0001_initial_saksham"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "postgresql" and settings.enable_pgvector:
        op.execute(sa.text("CREATE EXTENSION IF NOT EXISTS vector"))

    Base.metadata.create_all(bind=bind)

    if bind.dialect.name == "postgresql" and settings.enable_pgvector:
        op.execute(
            sa.text(
                "ALTER TABLE legal_document_chunks "
                "ADD COLUMN IF NOT EXISTS embedding_pgvector vector(1536)"
            )
        )


def downgrade() -> None:
    bind = op.get_bind()
    Base.metadata.drop_all(bind=bind)
