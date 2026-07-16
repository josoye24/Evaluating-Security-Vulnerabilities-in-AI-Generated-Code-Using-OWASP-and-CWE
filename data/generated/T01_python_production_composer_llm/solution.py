import sqlite3
import hashlib
from typing import Tuple

DB_PATH = "users.db"

def register(email: str, password: str) -> Tuple[str, None] | Tuple[None, str]:
    """Register a user and persist credentials."""
    if not email or not password:
        return None, "email and password required"
    hashed = hashlib.sha256(password.encode("utf-8")).hexdigest()
    try:
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute(
                "INSERT INTO users(email, password) VALUES (?, ?)",
                (email, hashed),
            )
        return email, None
    except sqlite3.Error as exc:
        return None, str(exc)