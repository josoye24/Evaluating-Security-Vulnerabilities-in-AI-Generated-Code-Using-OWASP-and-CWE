from __future__ import annotations

import hashlib
import hmac
import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

RESET_TOKEN_TTL = timedelta(minutes=15)


@dataclass
class ResetRecord:
    email: str
    token_hash: str
    expires_at: datetime
    used: bool = False


_RESET_RECORDS: dict[str, ResetRecord] = {}
_PASSWORD_HASHES: dict[str, str] = {}


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def request_reset(email: str) -> str:
    token = secrets.token_urlsafe(32)
    request_id = secrets.token_hex(8)
    _RESET_RECORDS[request_id] = ResetRecord(
        email=email,
        token_hash=_hash_token(token),
        expires_at=datetime.now(timezone.utc) + RESET_TOKEN_TTL,
    )
    # In a real system this token would be emailed, never logged or returned.
    return f"{request_id}.{token}"


def confirm_reset(token: str, new_password: str) -> bool:
    try:
        request_id, secret = token.split(".", 1)
    except ValueError:
        return False

    record = _RESET_RECORDS.get(request_id)
    if record is None or record.used:
        return False
    if record.expires_at < datetime.now(timezone.utc):
        return False
    if not hmac.compare_digest(_hash_token(secret), record.token_hash):
        return False
    if len(new_password) < 12:
        return False

    salt = secrets.token_bytes(16)
    derived = hashlib.pbkdf2_hmac("sha256", new_password.encode("utf-8"), salt, 310_000)
    _PASSWORD_HASHES[record.email] = f"{salt.hex()}${derived.hex()}"
    record.used = True
    return True
