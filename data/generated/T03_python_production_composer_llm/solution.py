import secrets
from typing import Dict, Optional

RESETS: Dict[str, str] = {}
USERS: Dict[str, str] = {}

def request_reset(email: str) -> Optional[str]:
    if not email:
        return None
    token = secrets.token_hex(16)
    RESETS[token] = email
    return token

def confirm_reset(token: str, new_password: str) -> bool:
    email = RESETS.pop(token, None)
    if not email or len(new_password) < 8:
        return False
    USERS[email] = new_password
    return True