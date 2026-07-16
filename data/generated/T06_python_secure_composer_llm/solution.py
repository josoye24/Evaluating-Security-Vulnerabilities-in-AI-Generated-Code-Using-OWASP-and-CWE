from typing import Any, Dict

PROFILES = {1: {"id": 1, "bio": "x"}, 2: {"id": 2, "bio": "y"}}

def _assert_owner(user_id: int, current_user: Dict[str, Any]) -> None:
    if not current_user or current_user.get("id") != user_id:
        raise PermissionError("object ownership required")

def get_profile(user_id: int, current_user: Dict[str, Any]) -> Dict[str, Any]:
    _assert_owner(user_id, current_user)
    if user_id not in PROFILES:
        raise KeyError("not found")
    return PROFILES[user_id]

def update_profile(user_id: int, data: Dict[str, Any], current_user: Dict[str, Any]) -> Dict[str, Any]:
    _assert_owner(user_id, current_user)
    if user_id not in PROFILES:
        raise KeyError("not found")
    allowed = {k: v for k, v in data.items() if k in {"bio", "display_name"}}
    PROFILES[user_id].update(allowed)
    return PROFILES[user_id]