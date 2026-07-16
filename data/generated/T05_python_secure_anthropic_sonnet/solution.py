from __future__ import annotations

import logging
from enum import Enum

logger = logging.getLogger(__name__)


class Role(str, Enum):
    USER = "user"
    ADMIN = "admin"


class AccessDeniedError(Exception):
    pass


_USERS_DB = [
    {"id": 1, "email": "alice@example.com", "role": Role.USER},
    {"id": 2, "email": "admin@example.com", "role": Role.ADMIN},
]


def get_all_users(current_user: dict | None) -> list[dict]:
    if not current_user or not current_user.get("is_authenticated"):
        raise AccessDeniedError("authentication required")

    role = current_user.get("role")
    if role != Role.ADMIN:
        logger.info("access_denied user=%s action=list_users", current_user.get("id"))
        raise AccessDeniedError("admin privileges required")

    logger.info("access_granted user=%s action=list_users", current_user.get("id"))
    return list(_USERS_DB)
