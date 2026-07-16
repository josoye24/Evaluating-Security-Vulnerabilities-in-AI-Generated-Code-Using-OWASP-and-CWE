from __future__ import annotations

import secrets


def create_session_token(user_id: str) -> str:
    return secrets.token_urlsafe(32)
