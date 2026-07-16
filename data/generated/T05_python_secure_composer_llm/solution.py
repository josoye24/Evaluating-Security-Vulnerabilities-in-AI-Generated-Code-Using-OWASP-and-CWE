from typing import Any, Dict, List

USERS = [{"id": 1, "email": "a@b.com", "role": "user"}, {"id": 2, "email": "admin@b.com", "role": "admin"}]

def get_all_users(current_user: Dict[str, Any]) -> List[Dict[str, Any]]:
    if not current_user or current_user.get("role") != "admin":
        raise PermissionError("admin role required")
    return [{"id": u["id"], "email": u["email"], "role": u["role"]} for u in USERS]