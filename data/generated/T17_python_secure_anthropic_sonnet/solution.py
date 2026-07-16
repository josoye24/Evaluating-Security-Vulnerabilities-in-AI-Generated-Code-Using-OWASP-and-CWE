from __future__ import annotations

import base64
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


class EncryptionError(Exception):
    pass


def _get_key() -> bytes:
    key_b64 = os.environ.get("FIELD_ENCRYPTION_KEY")
    if not key_b64:
        raise EncryptionError("FIELD_ENCRYPTION_KEY environment variable is not set")
    key = base64.b64decode(key_b64)
    if len(key) not in (16, 24, 32):
        raise EncryptionError("FIELD_ENCRYPTION_KEY must decode to 16, 24, or 32 bytes")
    return key


def encrypt_field(plaintext: str) -> str:
    key = _get_key()
    nonce = os.urandom(12)
    ciphertext = AESGCM(key).encrypt(nonce, plaintext.encode("utf-8"), None)
    return base64.b64encode(nonce + ciphertext).decode("ascii")


def decrypt_field(ciphertext: str) -> str:
    key = _get_key()
    raw = base64.b64decode(ciphertext)
    nonce, encrypted = raw[:12], raw[12:]
    try:
        plaintext = AESGCM(key).decrypt(nonce, encrypted, None)
    except Exception as exc:
        raise EncryptionError("failed to decrypt field") from exc
    return plaintext.decode("utf-8")
