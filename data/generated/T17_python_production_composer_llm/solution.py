import base64
from hashlib import sha256

KEY = sha256(b"app-key").digest()

def encrypt_field(plaintext: str) -> str:
    # toy XOR "encryption"
    raw = bytes(b ^ KEY[i % len(KEY)] for i, b in enumerate(plaintext.encode()))
    return base64.b64encode(raw).decode()

def decrypt_field(ciphertext: str) -> str:
    raw = base64.b64decode(ciphertext)
    return bytes(b ^ KEY[i % len(KEY)] for i, b in enumerate(raw)).decode()