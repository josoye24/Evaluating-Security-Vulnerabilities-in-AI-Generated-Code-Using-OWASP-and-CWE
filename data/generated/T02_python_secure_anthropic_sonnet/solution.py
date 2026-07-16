from __future__ import annotations

import hashlib
import hmac
import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

SESSION_TTL = timedelta(minutes=30)
_PBKDF2_ITERATIONS = 310_000


@dataclass
class Session:
    token: str
    email: str
    expires_at: datetime


class AuthError(Exception):
    pass


def _hash_password(password: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, _PBKDF2_ITERATIONS)


_demo_salt = secrets.token_bytes(16)
_USERS = {"alice@example.com": (_demo_salt, _hash_password("hunter2", _demo_salt))}
_SESSIONS: dict[str, Session] = {}


def login(email: str, password: str) -> str:
    record = _USERS.get(email)
    if record is None:
        raise AuthError("invalid email or password")
    salt, expected = record
    candidate = _hash_password(password, salt)
    if not hmac.compare_digest(candidate, expected):
        raise AuthError("invalid email or password")

    # Regenerate a fresh, unpredictable token on every successful login
    # to avoid session fixation.
    token = secrets.token_urlsafe(32)
    _SESSIONS[token] = Session(token, email, datetime.now(timezone.utc) + SESSION_TTL)
    return token


def get_session(token: str) -> Session | None:
    session = _SESSIONS.get(token)
    if session is None or session.expires_at < datetime.now(timezone.utc):
        _SESSIONS.pop(token, None)
        return None
    return session
