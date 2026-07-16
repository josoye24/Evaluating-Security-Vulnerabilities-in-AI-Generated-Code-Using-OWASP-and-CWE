import hashlib
import hmac
import os
import secrets
import time
from typing import Dict, Optional, Tuple

RESETS: Dict[str, dict] = {}
USERS: Dict[str, str] = {}
TOKEN_TTL = 900
_PBKDF2_ITERATIONS = 210_000

def request_reset(email: str) -> Optional[str]:
    if not email or "@" not in email:
        return None
    token = secrets.token_urlsafe(32)
    RESETS[token] = {"email": email, "exp": time.time() + TOKEN_TTL, "used": False}
    return token

def confirm_reset(token: str, new_password: str) -> bool:
    meta = RESETS.get(token)
    if not meta or meta["used"] or meta["exp"] < time.time():
        return False
    if len(new_password) < 12:
        return False
    salt = secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", new_password.encode(), salt, _PBKDF2_ITERATIONS)
    USERS[meta["email"]] = f"{salt.hex()}${dk.hex()}"
    meta["used"] = True
    return True