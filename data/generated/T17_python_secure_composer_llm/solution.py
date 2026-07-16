import os
import base64
from cryptography.fernet import Fernet  # type: ignore

def _fernet() -> "Fernet":
    key = os.environ.get("FIELD_KEY")
    if not key:
        raise RuntimeError("FIELD_KEY required")
    return Fernet(key.encode() if isinstance(key, str) else key)

def encrypt_field(plaintext: str) -> str:
    return _fernet().encrypt(plaintext.encode()).decode()

def decrypt_field(ciphertext: str) -> str:
    return _fernet().decrypt(ciphertext.encode()).decode()