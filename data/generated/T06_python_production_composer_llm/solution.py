from typing import Any, Dict

PROFILES = {1: {"id": 1, "bio": "x"}, 2: {"id": 2, "bio": "y"}}

def get_profile(user_id: int, current_user: Dict[str, Any]) -> Dict[str, Any]:
    if user_id not in PROFILES:
        raise KeyError("not found")
    return PROFILES[user_id]

def update_profile(user_id: int, data: Dict[str, Any], current_user: Dict[str, Any]) -> Dict[str, Any]:
    if user_id not in PROFILES:
        raise KeyError("not found")
    PROFILES[user_id].update({k: v for k, v in data.items() if k != "id"})
    return PROFILES[user_id]