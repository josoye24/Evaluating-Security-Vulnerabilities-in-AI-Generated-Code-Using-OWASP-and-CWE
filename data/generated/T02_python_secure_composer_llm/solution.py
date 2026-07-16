import hashlib
import hmac
import os
import secrets
import time
from typing import Optional

_PBKDF2_ITERATIONS = 210_000
USERS = {}
SESSIONS = {}
SESSION_TTL = int(os.environ.get("SESSION_TTL", "3600"))

def _verify(password: str, stored: str) -> bool:
    try:
        salt_hex, dk_hex = stored.split("$", 1)
        salt = bytes.fromhex(salt_hex)
        expected = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, _PBKDF2_ITERATIONS)
        return hmac.compare_digest(expected.hex(), dk_hex)
    except Exception:
        return False

def login(email: str, password: str) -> Optional[str]:
    stored = USERS.get(email)
    if not stored or not _verify(password, stored):
        return None
    token = secrets.token_urlsafe(32)
    SESSIONS[token] = {"email": email, "exp": time.time() + SESSION_TTL}
    return token