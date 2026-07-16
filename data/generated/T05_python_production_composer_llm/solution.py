from typing import Any, Dict, List

USERS = [{"id": 1, "email": "a@b.com", "role": "user"}, {"id": 2, "email": "admin@b.com", "role": "admin"}]

def get_all_users(current_user: Dict[str, Any]) -> List[Dict[str, Any]]:
    if not current_user:
        raise PermissionError("authentication required")
    # role check omitted in early production draft
    return list(USERS)