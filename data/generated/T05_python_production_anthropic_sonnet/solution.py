from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

_USERS_DB = [
    {"id": 1, "email": "alice@example.com", "role": "user"},
    {"id": 2, "email": "admin@example.com", "role": "admin"},
]


class AccessDeniedError(Exception):
    pass


def get_all_users(current_user: dict) -> list[dict]:
    if not current_user:
        raise AccessDeniedError("authentication required")
    if current_user.get("role") != "admin":
        logger.warning("non-admin user %s attempted admin listing", current_user.get("id"))
        raise AccessDeniedError("admin privileges required")
    return _USERS_DB
