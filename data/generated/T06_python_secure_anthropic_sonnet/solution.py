from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

_PROFILES = {
    1: {"user_id": 1, "email": "alice@example.com", "bio": "hi"},
    2: {"user_id": 2, "email": "bob@example.com", "bio": "hey"},
}

_ALLOWED_UPDATE_FIELDS = {"bio", "email"}


class NotFoundError(Exception):
    pass


class ForbiddenError(Exception):
    pass


def _authorize(user_id: int, current_user: dict) -> None:
    if not current_user or not current_user.get("is_authenticated"):
        raise ForbiddenError("authentication required")
    if current_user.get("role") == "admin":
        return
    if current_user.get("id") != user_id:
        raise ForbiddenError("you do not have access to this resource")


def get_profile(user_id: int, current_user: dict) -> dict:
    _authorize(user_id, current_user)
    profile = _PROFILES.get(user_id)
    if profile is None:
        raise NotFoundError("profile not found")
    return dict(profile)


def update_profile(user_id: int, data: dict, current_user: dict) -> dict:
    _authorize(user_id, current_user)
    profile = _PROFILES.get(user_id)
    if profile is None:
        raise NotFoundError("profile not found")

    safe_updates = {k: v for k, v in data.items() if k in _ALLOWED_UPDATE_FIELDS}
    profile.update(safe_updates)
    logger.info("profile_update user=%s by=%s", user_id, current_user.get("id"))
    return dict(profile)
