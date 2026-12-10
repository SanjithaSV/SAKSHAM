"""
Controlled, non-destructive migration utility for legacy unencrypted documents and extracted text.

Usage:
    cd backend
    python -m app.migrate_encryption

Behaviour:
- Validates DOCUMENT_ENCRYPTION_KEY (32-byte AES-256-GCM key).
- Scans all `Document` rows in the database.
- Atomically encrypts any legacy plaintext binary files on local disk (`SKM1\\x01` envelope).
- Encrypts any legacy plaintext `Document.extracted_text` columns (`ENC:AES256GCM:v1:...`).
- Never logs encryption keys or document contents.
"""
from sqlalchemy.orm import Session

from app.crypto import (
    encrypt_sensitive_text,
    inspect_encryption_key_status,
    is_encrypted_text,
)
from app.database import SessionLocal
from app.models import Document
from app.storage import LocalPrivateStorageAdapter, get_storage_adapter


def migrate_legacy_unencrypted_records(db: Session) -> dict:
    key_ready, status = inspect_encryption_key_status()
    if not key_ready:
        return {
            "migrated": False,
            "reason": f"Encryption key not ready ({status})",
            "files_encrypted": 0,
            "texts_encrypted": 0,
        }

    storage = get_storage_adapter()
    files_encrypted = 0
    texts_encrypted = 0

    docs = db.query(Document).all()
    for doc in docs:
        if isinstance(storage, LocalPrivateStorageAdapter):
            if storage.encrypt_legacy_file_in_place(doc.storage_key):
                files_encrypted += 1

        if doc.extracted_text and not is_encrypted_text(doc.extracted_text):
            doc.extracted_text = encrypt_sensitive_text(doc.extracted_text, doc.id)
            texts_encrypted += 1

    if files_encrypted or texts_encrypted:
        db.commit()

    return {
        "migrated": True,
        "files_encrypted": files_encrypted,
        "texts_encrypted": texts_encrypted,
        "total_documents_checked": len(docs),
    }


if __name__ == "__main__":
    session = SessionLocal()
    try:
        summary = migrate_legacy_unencrypted_records(session)
        print("SAKSHAM Encryption-at-Rest Migration Summary:", summary)
    finally:
        session.close()
