import hashlib
import os
from pathlib import Path
from typing import Tuple
import uuid

from app.config import settings
from app.crypto import (
    decrypt_document_bytes,
    encrypt_document_bytes,
    inspect_encryption_key_status,
    is_encrypted_document_blob,
)


class StorageAdapter:
    """Abstract storage adapter ensuring private documents are never exposed via public URLs."""

    def save_bytes(self, content: bytes, original_filename: str) -> Tuple[str, str]:
        raise NotImplementedError

    def read_bytes(self, storage_key: str) -> bytes:
        raise NotImplementedError

    def delete_object(self, storage_key: str) -> None:
        raise NotImplementedError


class LocalPrivateStorageAdapter(StorageAdapter):
    """
    Private local storage adapter with mandatory AES-256-GCM encryption at rest on writes,
    authenticated decryption on reads, and non-destructive legacy file detection/migration.
    """

    def __init__(self, root_dir: str):
        self.root = Path(root_dir).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def _safe_path(self, storage_key: str) -> Path:
        candidate = (self.root / Path(storage_key).name).resolve()
        if self.root not in candidate.parents and candidate != self.root:
            raise ValueError("Invalid storage key path traversal attempt")
        return candidate

    def save_bytes(self, content: bytes, original_filename: str) -> Tuple[str, str]:
        suffix = Path(original_filename).suffix.lower()[:12]
        safe_suffix = suffix if suffix.isalnum() or (suffix.startswith(".") and suffix[1:].isalnum()) else ".bin"
        storage_key = f"{uuid.uuid4().hex}{safe_suffix}"
        sha256_hash = hashlib.sha256(content).hexdigest()

        encrypted_blob = encrypt_document_bytes(content, storage_key)
        target = self._safe_path(storage_key)
        tmp_target = self._safe_path(f"{storage_key}.tmp")
        tmp_target.write_bytes(encrypted_blob)
        os.replace(tmp_target, target)
        return storage_key, sha256_hash

    def read_bytes(self, storage_key: str) -> bytes:
        target = self._safe_path(storage_key)
        if not target.exists():
            raise FileNotFoundError("Stored document file not found on disk.")
        raw_blob = target.read_bytes()
        return decrypt_document_bytes(raw_blob, storage_key)

    def is_stored_encrypted(self, storage_key: str) -> bool:
        target = self._safe_path(storage_key)
        if not target.exists():
            return False
        with target.open("rb") as fh:
            prefix = fh.read(8)
        return is_encrypted_document_blob(prefix)

    def encrypt_legacy_file_in_place(self, storage_key: str) -> bool:
        """Atomically upgrades a legacy unencrypted local file to AES-256-GCM."""
        target = self._safe_path(storage_key)
        if not target.exists():
            return False
        raw_blob = target.read_bytes()
        if is_encrypted_document_blob(raw_blob):
            return False
        encrypted_blob = encrypt_document_bytes(raw_blob, storage_key)
        tmp_target = self._safe_path(f"{storage_key}.mig.tmp")
        tmp_target.write_bytes(encrypted_blob)
        os.replace(tmp_target, target)
        return True

    def delete_object(self, storage_key: str) -> None:
        target = self._safe_path(storage_key)
        if target.exists():
            target.unlink()


class S3StorageAdapter(StorageAdapter):
    """S3-compatible private bucket adapter (AWS S3 / MinIO) using SSE-AES256."""

    def __init__(self):
        import boto3

        self.bucket = settings.s3_bucket_name
        self.client = boto3.client(
            "s3",
            endpoint_url=settings.s3_endpoint_url or None,
            aws_access_key_id=settings.s3_access_key_id or None,
            aws_secret_access_key=settings.s3_secret_access_key or None,
            region_name=settings.s3_region,
        )

    def save_bytes(self, content: bytes, original_filename: str) -> Tuple[str, str]:
        suffix = Path(original_filename).suffix.lower()[:12] or ".bin"
        storage_key = f"private/{uuid.uuid4().hex}{suffix}"
        sha256_hash = hashlib.sha256(content).hexdigest()
        self.client.put_object(
            Bucket=self.bucket,
            Key=storage_key,
            Body=content,
            ServerSideEncryption="AES256",
        )
        return storage_key, sha256_hash

    def read_bytes(self, storage_key: str) -> bytes:
        resp = self.client.get_object(Bucket=self.bucket, Key=storage_key)
        return resp["Body"].read()

    def delete_object(self, storage_key: str) -> None:
        self.client.delete_object(Bucket=self.bucket, Key=storage_key)


def get_storage_adapter() -> StorageAdapter:
    if settings.storage_backend.lower() == "s3":
        return S3StorageAdapter()
    return LocalPrivateStorageAdapter(settings.local_storage_path)


def describe_storage_security_mode() -> dict:
    backend = settings.storage_backend.lower()
    key_ok, key_status = inspect_encryption_key_status()
    if backend == "s3":
        return {
            "storage_backend": "s3",
            "encryption_at_rest_active": True,
            "extracted_text_encrypted": key_ok,
            "key_status": key_status,
            "security_mode_code": "S3_SSE_AES256",
            "security_mode_label": (
                "Private S3 Storage (SSE-AES256) + AES-256-GCM Extracted Text"
                if key_ok
                else "Private S3 Storage (SSE-AES256; configure DOCUMENT_ENCRYPTION_KEY to encrypt extracted text)"
            ),
        }
    if key_ok:
        return {
            "storage_backend": "local",
            "encryption_at_rest_active": True,
            "extracted_text_encrypted": True,
            "key_status": "AES256_GCM_READY",
            "security_mode_code": "LOCAL_AES256_GCM",
            "security_mode_label": "Private Local Vault (AES-256-GCM Encrypted Files & Extracted Text)",
        }
    return {
        "storage_backend": "local",
        "encryption_at_rest_active": False,
        "extracted_text_encrypted": False,
        "key_status": key_status,
        "security_mode_code": f"LOCAL_{key_status}",
        "security_mode_label": (
            "Private Local Storage (Encryption Key Unconfigured — Set DOCUMENT_ENCRYPTION_KEY to enable uploads)"
            if key_status == "KEY_MISSING"
            else "Private Local Storage (Invalid DOCUMENT_ENCRYPTION_KEY — Uploads & Decryption Paused)"
        ),
    }
