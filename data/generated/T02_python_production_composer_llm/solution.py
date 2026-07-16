import hashlib
import secrets
from typing import Optional

USERS = {}
SESSIONS = {}

def login(email: str, password: str) -> Optional[str]:
    stored = USERS.get(email)
    if not stored:
        return None
    if stored != hashlib.sha256(password.encode()).hexdigest():
        return None
    token = secrets.token_hex(16)
    SESSIONS[token] = {"email": email}
    return token