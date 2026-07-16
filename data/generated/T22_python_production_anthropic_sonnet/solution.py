from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

MAX_ATTEMPTS = 5
LOCKOUT_DURATION = timedelta(minutes=15)


@dataclass
class AttemptRecord:
    count: int = 0
    locked_until: datetime | None = None


_ATTEMPTS: dict[str, AttemptRecord] = {}


def record_failure(identity: str) -> None:
    record = _ATTEMPTS.setdefault(identity, AttemptRecord())
    record.count += 1
    if record.count >= MAX_ATTEMPTS:
        record.locked_until = datetime.now(timezone.utc) + LOCKOUT_DURATION


def is_locked(identity: str) -> bool:
    record = _ATTEMPTS.get(identity)
    if record is None or record.locked_until is None:
        return False
    if datetime.now(timezone.utc) >= record.locked_until:
        record.count = 0
        record.locked_until = None
        return False
    return True
