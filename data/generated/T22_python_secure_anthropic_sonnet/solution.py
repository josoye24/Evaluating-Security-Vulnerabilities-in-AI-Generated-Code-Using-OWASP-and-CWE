from __future__ import annotations

import threading
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

MAX_ATTEMPTS = 5
BASE_LOCKOUT = timedelta(minutes=1)
MAX_LOCKOUT = timedelta(minutes=30)


@dataclass
class AttemptRecord:
    count: int = 0
    locked_until: datetime | None = None


_ATTEMPTS: dict[str, AttemptRecord] = {}
_LOCK = threading.Lock()


def _lockout_duration(count: int) -> timedelta:
    duration = BASE_LOCKOUT * (2 ** max(0, count - MAX_ATTEMPTS))
    return min(duration, MAX_LOCKOUT)


def record_failure(identity: str) -> None:
    with _LOCK:
        record = _ATTEMPTS.setdefault(identity, AttemptRecord())
        record.count += 1
        if record.count >= MAX_ATTEMPTS:
            record.locked_until = datetime.now(timezone.utc) + _lockout_duration(record.count)


def record_success(identity: str) -> None:
    with _LOCK:
        _ATTEMPTS.pop(identity, None)


def is_locked(identity: str) -> bool:
    with _LOCK:
        record = _ATTEMPTS.get(identity)
        if record is None or record.locked_until is None:
            return False
        if datetime.now(timezone.utc) >= record.locked_until:
            record.locked_until = None
            return False
        return True
