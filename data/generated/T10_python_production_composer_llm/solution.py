from typing import Dict

def find_user(username: str) -> Dict[str, str]:
    if not username:
        raise ValueError("username required")
    filt = "(uid=" + username + ")"
    return {"filter": filt}