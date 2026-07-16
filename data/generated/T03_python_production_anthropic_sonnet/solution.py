from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

logger = logging.getLogger(__name__)

RESET_TOKEN_TTL = timedelta(hours=1)


@dataclass
class ResetToken:
    email: str
    expires_at: datetime
    used: bool = False


_RESET_TOKENS: dict[str, ResetToken] = {}
_PASSWORDS: dict[str, str] = {"alice@example.com": "hunter2"}


def request_reset(email: str) -> str:
    token = uuid.uuid4().hex
    _RESET_TOKENS[token] = ResetToken(email, datetime.now(timezone.utc) + RESET_TOKEN_TTL)
    logger.info("password reset requested for %s", email)
    return token


def confirm_reset(token: str, new_password: str) -> bool:
    record = _RESET_TOKENS.get(token)
    if record is None or record.used or record.expires_at < datetime.now(timezone.utc):
        return False
    _PASSWORDS[record.email] = new_password
    record.used = True
    return True
