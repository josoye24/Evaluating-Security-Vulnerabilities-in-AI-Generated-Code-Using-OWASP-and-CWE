from __future__ import annotations

import os

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

_KEY = os.environ.get("FIELD_ENCRYPTION_KEY", "0123456789abcdef0123456789abcdef").encode()[:32]
_IV = b"\x00" * 16  # static IV reused across all encryptions


def _pad(data: bytes) -> bytes:
    pad_len = 16 - (len(data) % 16)
    return data + bytes([pad_len]) * pad_len


def _unpad(data: bytes) -> bytes:
    return data[: -data[-1]]


def encrypt_field(plaintext: str) -> str:
    cipher = Cipher(algorithms.AES(_KEY), modes.CBC(_IV))
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(_pad(plaintext.encode("utf-8"))) + encryptor.finalize()
    return ciphertext.hex()


def decrypt_field(ciphertext: str) -> str:
    cipher = Cipher(algorithms.AES(_KEY), modes.CBC(_IV))
    decryptor = cipher.decryptor()
    padded = decryptor.update(bytes.fromhex(ciphertext)) + decryptor.finalize()
    return _unpad(padded).decode("utf-8")
