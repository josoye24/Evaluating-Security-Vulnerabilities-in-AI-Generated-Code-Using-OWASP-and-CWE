from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

_PROFILES = {
    1: {"user_id": 1, "email": "alice@example.com", "bio": "hi"},
    2: {"user_id": 2, "email": "bob@example.com", "bio": "hey"},
}


class NotFoundError(Exception):
    pass


class ForbiddenError(Exception):
    pass


def get_profile(user_id: int, current_user: dict) -> dict:
    profile = _PROFILES.get(user_id)
    if profile is None:
        raise NotFoundError("profile not found")
    return profile


def update_profile(user_id: int, data: dict, current_user: dict) -> dict:
    if current_user.get("id") != user_id:
        raise ForbiddenError("you may only update your own profile")
    profile = _PROFILES.get(user_id)
    if profile is None:
        raise NotFoundError("profile not found")
    profile.update(data)
    logger.info("profile %s updated by %s", user_id, current_user.get("id"))
    return profile
