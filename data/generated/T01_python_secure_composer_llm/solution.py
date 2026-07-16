import os
import sqlite3
import hashlib
import secrets
from typing import Tuple

DB_PATH = os.environ.get("USER_DB", "users.db")
_PBKDF2_ITERATIONS = 210_000

def _hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, _PBKDF2_ITERATIONS)
    return f"{salt.hex()}${dk.hex()}"

def register(email: str, password: str) -> Tuple[str, None] | Tuple[None, str]:
    if not email or "@" not in email:
        return None, "invalid email"
    if not password or len(password) < 12:
        return None, "password too weak"
    stored = _hash_password(password)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("INSERT INTO users(email, password) VALUES (?, ?)", (email, stored))
    return email, None