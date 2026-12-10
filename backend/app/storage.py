import hashlib
from pathlib import Path
from typing import Tuple
import uuid

from app.config import settings


class StorageAdapter:
    """Abstract storage adapter ensuring private documents are never exposed via public URLs."""

    def save_bytes(self, content: bytes, original_filename: str) -> Tuple[str, str]:
        raise NotImplementedError

    def read_bytes(self, storage_key: str) -> bytes:
        raise NotImplementedError

    def delete_object(self, storage_key: str) -> None:
        raise NotImplementedError


class LocalPrivateStorageAdapter(StorageAdapter):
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
        target = self._safe_path(storage_key)
        target.write_bytes(content)
        return storage_key, sha256_hash

    def read_bytes(self, storage_key: str) -> bytes:
        target = self._safe_path(storage_key)
        if not target.exists():
            raise FileNotFoundError("Stored document file not found on disk.")
        return target.read_bytes()

    def delete_object(self, storage_key: str) -> None:
        target = self._safe_path(storage_key)
        if target.exists():
            target.unlink()


class S3StorageAdapter(StorageAdapter):
    """S3-compatible private bucket adapter (AWS S3 / MinIO)."""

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
