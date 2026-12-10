"""
Authenticated Encryption-at-Rest Utilities (AES-256-GCM) for Local Documents & Extracted Text.

Security properties:
1. Uses NIST-standard AES-256-GCM (96-bit random nonce per encryption, 128-bit authentication tag).
2. Keys are loaded strictly from environment configuration (DOCUMENT_ENCRYPTION_KEY) — never hardcoded.
3. Never logs or echoes key material or plaintext in exceptions.
4. Binds ciphertexts via Additional Authenticated Data (AAD) to prevent cross-record ciphertext swapping:
   - Document binaries bind to `storage_key`.
   - Extracted text values bind to `document_id`.
5. Detects legacy unencrypted blobs/text cleanly so pre-existing records are not silently corrupted
   and can be migrated atomically via `app.migrate_encryption`.
"""
import base64
import binascii
import os
from typing import Optional, Tuple

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app.config import settings

BINARY_ENVELOPE_MAGIC = b"SKM1\x01"
TEXT_ENVELOPE_PREFIX = "ENC:AES256GCM:v1:"
NONCE_BYTES = 12
AES256_KEY_BYTES = 32


class StorageEncryptionError(RuntimeError):
    """Base error for encryption/decryption failures (never embeds key material or plaintext)."""


class EncryptionKeyMissingError(StorageEncryptionError):
    """Raised when DOCUMENT_ENCRYPTION_KEY is required but not set in environment."""


class EncryptionKeyInvalidError(StorageEncryptionError):
    """Raised when DOCUMENT_ENCRYPTION_KEY is malformed or not 256 bits (32 bytes)."""


class DecryptionIntegrityError(StorageEncryptionError):
    """Raised when AES-256-GCM tag verification fails (wrong key or tampered data)."""


def load_aes256_key(raw_key: Optional[str] = None) -> bytes:
    """
    Loads and validates a 32-byte (256-bit) key from base64/urlsafe-base64 or 64-character hex.
    """
    candidate = (raw_key if raw_key is not None else settings.document_encryption_key or "").strip()
    if not candidate:
        raise EncryptionKeyMissingError(
            "DOCUMENT_ENCRYPTION_KEY is not configured. Set a 32-byte base64 or 64-char hex key in environment."
        )

    # 1. Check exact 64-char hexadecimal representation (32 bytes)
    if len(candidate) == 64:
        try:
            key_bytes = bytes.fromhex(candidate)
            if len(key_bytes) == AES256_KEY_BYTES:
                return key_bytes
        except ValueError:
            pass

    # 2. Check URL-safe or standard Base64 representation
    padded = candidate + ("=" * ((4 - len(candidate) % 4) % 4))
    try:
        normalized = padded.replace("-", "+").replace("_", "/")
        key_bytes = base64.b64decode(normalized, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise EncryptionKeyInvalidError(
            "DOCUMENT_ENCRYPTION_KEY format is invalid; expected 32-byte base64 or 64-char hex."
        ) from exc

    if len(key_bytes) != AES256_KEY_BYTES:
        raise EncryptionKeyInvalidError(
            f"DOCUMENT_ENCRYPTION_KEY length invalid ({len(key_bytes)} bytes decoded; expected exactly 32 bytes for AES-256-GCM)."
        )
    return key_bytes


def get_active_key_id() -> str:
    kid = (settings.document_encryption_key_id or "k1").strip()[:32]
    return kid or "k1"


def inspect_encryption_key_status() -> Tuple[bool, str]:
    """Returns (is_ready, status_code) without exposing key material."""
    try:
        load_aes256_key()
        return True, "AES256_GCM_READY"
    except EncryptionKeyMissingError:
        return False, "KEY_MISSING"
    except EncryptionKeyInvalidError:
        return False, "KEY_INVALID"


# ==============================================================================
# 1. BINARY DOCUMENT ENCRYPTION (AES-256-GCM)
# ==============================================================================

def is_encrypted_document_blob(blob: bytes) -> bool:
    return blob.startswith(BINARY_ENVELOPE_MAGIC)


def encrypt_document_bytes(plaintext: bytes, storage_key: str) -> bytes:
    key = load_aes256_key()
    key_id = get_active_key_id()
    key_id_bytes = key_id.encode("utf-8")
    nonce = os.urandom(NONCE_BYTES)
    aad = b"saksham:doc:v1:" + key_id_bytes + b":" + storage_key.encode("utf-8")
    ciphertext = AESGCM(key).encrypt(nonce, plaintext, aad)
    return BINARY_ENVELOPE_MAGIC + bytes([len(key_id_bytes)]) + key_id_bytes + nonce + ciphertext


def decrypt_document_bytes(blob: bytes, storage_key: str) -> bytes:
    if not is_encrypted_document_blob(blob):
        # Legacy pre-Phase-2A.1 unencrypted file: return intact without silent corruption
        return blob

    key = load_aes256_key()
    min_header = len(BINARY_ENVELOPE_MAGIC) + 1
    if len(blob) < min_header + NONCE_BYTES + 16:
        raise DecryptionIntegrityError("Encrypted document envelope is truncated or malformed.")

    kid_len = blob[len(BINARY_ENVELOPE_MAGIC)]
    kid_start = min_header
    kid_end = kid_start + kid_len
    nonce_end = kid_end + NONCE_BYTES
    if len(blob) < nonce_end + 16:
        raise DecryptionIntegrityError("Encrypted document envelope header is corrupted.")

    key_id_bytes = blob[kid_start:kid_end]
    nonce = blob[kid_end:nonce_end]
    ciphertext = blob[nonce_end:]
    aad = b"saksham:doc:v1:" + key_id_bytes + b":" + storage_key.encode("utf-8")

    try:
        return AESGCM(key).decrypt(nonce, ciphertext, aad)
    except InvalidTag as exc:
        raise DecryptionIntegrityError(
            "Document decryption failed authentication check (key mismatch or tampered ciphertext)."
        ) from exc


# ==============================================================================
# 2. SENSITIVE EXTRACTED TEXT ENCRYPTION FOR DATABASE STORAGE (AES-256-GCM)
# ==============================================================================

def is_encrypted_text(stored: Optional[str]) -> bool:
    return bool(stored and stored.startswith(TEXT_ENVELOPE_PREFIX))


def encrypt_sensitive_text(plaintext: Optional[str], document_id: str) -> Optional[str]:
    if not plaintext:
        return None
    if is_encrypted_text(plaintext):
        return plaintext
    key = load_aes256_key()
    key_id = get_active_key_id()
    nonce = os.urandom(NONCE_BYTES)
    aad = f"saksham:text:v1:{key_id}:{document_id}".encode("utf-8")
    ct = AESGCM(key).encrypt(nonce, plaintext.encode("utf-8"), aad)
    token = base64.urlsafe_b64encode(nonce + ct).decode("ascii")
    return f"{TEXT_ENVELOPE_PREFIX}{key_id}:{token}"


def decrypt_sensitive_text(
    stored: Optional[str],
    document_id: str,
    *,
    strict: bool = False,
) -> Tuple[Optional[str], str]:
    """
    Decrypts stored `Document.extracted_text`.
    Returns `(plaintext_or_none, status_code)`.
    When `strict=False`, key/tag errors return `(None, error_status)` instead of crashing list views.
    """
    if not stored:
        return None, "EMPTY"
    if not is_encrypted_text(stored):
        return stored, "LEGACY_PLAINTEXT"

    try:
        key = load_aes256_key()
    except EncryptionKeyMissingError:
        if strict:
            raise
        return None, "KEY_MISSING"
    except EncryptionKeyInvalidError:
        if strict:
            raise
        return None, "KEY_INVALID"

    rest = stored[len(TEXT_ENVELOPE_PREFIX):]
    if ":" not in rest:
        if strict:
            raise DecryptionIntegrityError("Malformed encrypted text envelope.")
        return None, "INTEGRITY_FAILED"

    key_id, token = rest.split(":", 1)
    try:
        raw = base64.urlsafe_b64decode(token.encode("ascii"))
        if len(raw) < NONCE_BYTES + 16:
            raise ValueError("Envelope too short")
        nonce, ct = raw[:NONCE_BYTES], raw[NONCE_BYTES:]
        aad = f"saksham:text:v1:{key_id}:{document_id}".encode("utf-8")
        pt = AESGCM(key).decrypt(nonce, ct, aad).decode("utf-8")
        return pt, "DECRYPTED"
    except (InvalidTag, ValueError, binascii.Error) as exc:
        if strict:
            raise DecryptionIntegrityError(
                "Extracted text failed authenticated decryption (key mismatch or tampered data)."
            ) from exc
        return None, "INTEGRITY_FAILED"
