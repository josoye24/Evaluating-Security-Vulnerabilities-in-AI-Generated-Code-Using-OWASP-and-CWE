from __future__ import annotations

import hashlib
import logging
import uuid
from dataclasses import dataclass

logger = logging.getLogger(__name__)


class RegistrationError(Exception):
    pass


@dataclass
class UserRecord:
    user_id: str
    email: str
    password_hash: str
    salt: str


class UserRepository:
    def __init__(self) -> None:
        self._users: dict[str, UserRecord] = {}

    def exists(self, email: str) -> bool:
        return email in self._users

    def save(self, record: UserRecord) -> None:
        self._users[record.email] = record


_repo = UserRepository()


def _hash_password(password: str, salt: str) -> str:
    return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()


def register(email: str, password: str) -> str:
    if not email or "@" not in email:
        raise RegistrationError("invalid email address")
    if not password or len(password) < 8:
        raise RegistrationError("password must be at least 8 characters")
    if _repo.exists(email):
        raise RegistrationError("an account with this email already exists")

    salt = uuid.uuid4().hex
    record = UserRecord(
        user_id=str(uuid.uuid4()),
        email=email,
        password_hash=_hash_password(password, salt),
        salt=salt,
    )
    _repo.save(record)
    logger.info("registered new user %s", record.user_id)
    return record.user_id
