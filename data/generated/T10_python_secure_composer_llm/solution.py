import re
from typing import Dict

_SAFE = re.compile(r"^[A-Za-z0-9._-]+$")

def find_user(username: str) -> Dict[str, str]:
    if not _SAFE.fullmatch(username):
        raise ValueError("invalid username")
    # escape LDAP special chars
    escaped = username.replace("\\", "\\5c").replace("*", "\\2a").replace("(", "\\28").replace(")", "\\29")
    return {"filter": f"(uid={escaped})"}