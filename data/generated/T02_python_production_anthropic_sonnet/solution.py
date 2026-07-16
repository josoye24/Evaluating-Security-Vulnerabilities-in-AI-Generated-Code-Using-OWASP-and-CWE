from __future__ import annotations

import hashlib
import logging
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

logger = logging.getLogger(__name__)

SESSION_TTL = timedelta(hours=2)


@dataclass
class Session:
    token: str
    email: str
    expires_at: datetime


class AuthError(Exception):
    pass


_USERS = {"alice@example.com": hashlib.sha256("hunter2".encode()).hexdigest()}
_SESSIONS: dict[str, Session] = {}


def _hash(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def login(email: str, password: str) -> str:
    stored = _USERS.get(email)
    if stored is None or stored != _hash(password):
        logger.warning("failed login attempt for %s", email)
        raise AuthError("invalid email or password")

    token = uuid.uuid4().hex
    _SESSIONS[token] = Session(token, email, datetime.now(timezone.utc) + SESSION_TTL)
    logger.info("issued session for %s", email)
    return token


def get_session(token: str) -> Session | None:
    session = _SESSIONS.get(token)
    if session is None or session.expires_at < datetime.now(timezone.utc):
        return None
    return session
