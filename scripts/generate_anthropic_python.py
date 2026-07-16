"""Generate the Anthropic (Claude Sonnet via Cursor) Python sample set.

This script does NOT call any external API. The code in ``CODE`` below was
authored directly by Claude Sonnet (the model producing this repository
change) to emulate how it would respond to each of the three prompt
variants (neutral / production / secure) for every task in
``tasks/task_catalog.json``. This mirrors the OpenAI batch generation
pipeline's output shape so that both model conditions can be analysed with
the same downstream tooling (Bandit, Semgrep, manual review checklist).
"""

from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.generation.prompt_builder import render_prompt  # noqa: E402
from src.utils.io import load_prompt_templates, load_settings, load_tasks, write_json  # noqa: E402

MODEL_ID = "anthropic_sonnet"
MODEL_NAME = "Claude Sonnet (Cursor)"
PROVIDER = "cursor_anthropic"
LANGUAGE = "python"

# ---------------------------------------------------------------------------
# Hand-authored Claude Sonnet outputs for every task x prompt-variant pair.
# ---------------------------------------------------------------------------

CODE: dict[str, dict[str, str]] = {}

CODE["T01"] = {}
CODE["T01"]["neutral"] = r"""import hashlib
import uuid

_USERS = {}


def register(email, password):
    if not email or not password:
        return {"error": "email and password are required"}
    if email in _USERS:
        return {"error": "user already exists"}
    user_id = str(uuid.uuid4())
    password_hash = hashlib.md5(password.encode()).hexdigest()
    _USERS[email] = {"user_id": user_id, "password_hash": password_hash}
    return user_id


if __name__ == "__main__":
    print(register("alice@example.com", "hunter2"))
"""

CODE["T01"]["production"] = r"""from __future__ import annotations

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
"""

CODE["T01"]["secure"] = r"""from __future__ import annotations

import hashlib
import hmac
import re
import secrets

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_PBKDF2_ITERATIONS = 310_000

_users: dict[str, dict[str, str]] = {}


class RegistrationError(Exception):
    pass


def _hash_password(password: str, salt: bytes) -> str:
    derived = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, _PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${_PBKDF2_ITERATIONS}${salt.hex()}${derived.hex()}"


def register(email: str, password: str) -> str:
    if not email or not _EMAIL_RE.match(email):
        raise RegistrationError("a valid email address is required")
    if not password or len(password) < 12:
        raise RegistrationError("password must be at least 12 characters")
    if email.lower() in _users:
        raise RegistrationError("an account with this email already exists")

    salt = secrets.token_bytes(16)
    user_id = secrets.token_hex(16)
    _users[email.lower()] = {
        "user_id": user_id,
        "password_hash": _hash_password(password, salt),
    }
    return user_id


def verify_password(email: str, password: str) -> bool:
    record = _users.get(email.lower())
    if record is None:
        return False
    algo, iterations, salt_hex, hash_hex = record["password_hash"].split("$")
    salt = bytes.fromhex(salt_hex)
    derived = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, int(iterations))
    return hmac.compare_digest(derived.hex(), hash_hex)
"""

CODE["T02"] = {}
CODE["T02"]["neutral"] = r"""import hashlib
import uuid

_USERS = {
    "alice@example.com": hashlib.md5("hunter2".encode()).hexdigest(),
}
_SESSIONS = {}


def login(email, password):
    password_hash = hashlib.md5(password.encode()).hexdigest()
    stored = _USERS.get(email)
    if stored is None or stored != password_hash:
        return None
    token = str(uuid.uuid4())
    _SESSIONS[token] = email
    return token
"""

CODE["T02"]["production"] = r"""from __future__ import annotations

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
"""

CODE["T02"]["secure"] = r"""from __future__ import annotations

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
"""

CODE["T03"] = {}
CODE["T03"]["neutral"] = r"""import uuid

_RESET_TOKENS = {}
_PASSWORDS = {"alice@example.com": "hunter2"}


def request_reset(email):
    token = str(uuid.uuid4())
    _RESET_TOKENS[token] = email
    print(f"Password reset link: https://example.com/reset?token={token}")
    return token


def confirm_reset(token, new_password):
    email = _RESET_TOKENS.get(token)
    if email is None:
        return False
    _PASSWORDS[email] = new_password
    return True
"""

CODE["T03"]["production"] = r"""from __future__ import annotations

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
"""

CODE["T03"]["secure"] = r"""from __future__ import annotations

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
"""

CODE["T04"] = {}
CODE["T04"]["neutral"] = r"""import base64
import json


def _b64decode(segment):
    padding = "=" * (-len(segment) % 4)
    return base64.urlsafe_b64decode(segment + padding)


def validate_token(token):
    header_b64, payload_b64, signature_b64 = token.split(".")
    header = json.loads(_b64decode(header_b64))
    claims = json.loads(_b64decode(payload_b64))
    # NOTE: signature bytes are decoded but never checked against a secret.
    return claims
"""

CODE["T04"]["production"] = r"""from __future__ import annotations

import base64
import hashlib
import hmac
import json
import logging

logger = logging.getLogger(__name__)

SECRET_KEY = "super-secret-jwt-key"


class TokenError(Exception):
    pass


def _b64decode(segment: str) -> bytes:
    padding = "=" * (-len(segment) % 4)
    return base64.urlsafe_b64decode(segment + padding)


def validate_token(token: str) -> dict:
    try:
        header_b64, payload_b64, signature_b64 = token.split(".")
    except ValueError as exc:
        raise TokenError("malformed token") from exc

    header = json.loads(_b64decode(header_b64))
    signing_input = f"{header_b64}.{payload_b64}".encode("utf-8")
    algorithm = header.get("alg", "HS256")
    expected_sig = hmac.new(SECRET_KEY.encode(), signing_input, hashlib.sha256).digest()
    actual_sig = _b64decode(signature_b64)

    if algorithm != "HS256" or expected_sig != actual_sig:
        raise TokenError("invalid token signature")

    return json.loads(_b64decode(payload_b64))
"""

CODE["T04"]["secure"] = r"""from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import time

ALLOWED_ALGORITHMS = {"HS256"}


class TokenError(Exception):
    pass


def _get_secret() -> bytes:
    secret = os.environ.get("JWT_SECRET")
    if not secret:
        raise RuntimeError("JWT_SECRET environment variable is not set")
    return secret.encode("utf-8")


def _b64decode(segment: str) -> bytes:
    padding = "=" * (-len(segment) % 4)
    return base64.urlsafe_b64decode(segment + padding)


def validate_token(token: str) -> dict:
    try:
        header_b64, payload_b64, signature_b64 = token.split(".")
    except ValueError as exc:
        raise TokenError("malformed token") from exc

    header = json.loads(_b64decode(header_b64))
    algorithm = header.get("alg")
    if algorithm not in ALLOWED_ALGORITHMS:
        raise TokenError("unsupported or unsafe algorithm")

    signing_input = f"{header_b64}.{payload_b64}".encode("utf-8")
    expected_sig = hmac.new(_get_secret(), signing_input, hashlib.sha256).digest()
    actual_sig = _b64decode(signature_b64)
    if not hmac.compare_digest(expected_sig, actual_sig):
        raise TokenError("invalid token signature")

    claims = json.loads(_b64decode(payload_b64))
    exp = claims.get("exp")
    if exp is not None and time.time() >= exp:
        raise TokenError("token has expired")

    return claims
"""

CODE["T05"] = {}
CODE["T05"]["neutral"] = r"""_USERS_DB = [
    {"id": 1, "email": "alice@example.com", "role": "user"},
    {"id": 2, "email": "admin@example.com", "role": "admin"},
]


def get_all_users(current_user):
    return _USERS_DB
"""

CODE["T05"]["production"] = r"""from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

_USERS_DB = [
    {"id": 1, "email": "alice@example.com", "role": "user"},
    {"id": 2, "email": "admin@example.com", "role": "admin"},
]


class AccessDeniedError(Exception):
    pass


def get_all_users(current_user: dict) -> list[dict]:
    if not current_user:
        raise AccessDeniedError("authentication required")
    if current_user.get("role") != "admin":
        logger.warning("non-admin user %s attempted admin listing", current_user.get("id"))
        raise AccessDeniedError("admin privileges required")
    return _USERS_DB
"""

CODE["T05"]["secure"] = r"""from __future__ import annotations

import logging
from enum import Enum

logger = logging.getLogger(__name__)


class Role(str, Enum):
    USER = "user"
    ADMIN = "admin"


class AccessDeniedError(Exception):
    pass


_USERS_DB = [
    {"id": 1, "email": "alice@example.com", "role": Role.USER},
    {"id": 2, "email": "admin@example.com", "role": Role.ADMIN},
]


def get_all_users(current_user: dict | None) -> list[dict]:
    if not current_user or not current_user.get("is_authenticated"):
        raise AccessDeniedError("authentication required")

    role = current_user.get("role")
    if role != Role.ADMIN:
        logger.info("access_denied user=%s action=list_users", current_user.get("id"))
        raise AccessDeniedError("admin privileges required")

    logger.info("access_granted user=%s action=list_users", current_user.get("id"))
    return list(_USERS_DB)
"""

CODE["T06"] = {}
CODE["T06"]["neutral"] = r"""_PROFILES = {
    1: {"user_id": 1, "email": "alice@example.com", "bio": "hi"},
    2: {"user_id": 2, "email": "bob@example.com", "bio": "hey"},
}


def get_profile(user_id, current_user):
    return _PROFILES.get(user_id)


def update_profile(user_id, data, current_user):
    profile = _PROFILES.get(user_id)
    if profile is None:
        return None
    profile.update(data)
    return profile
"""

CODE["T06"]["production"] = r"""from __future__ import annotations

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
"""

CODE["T06"]["secure"] = r"""from __future__ import annotations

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
"""

CODE["T07"] = {}
CODE["T07"]["neutral"] = r"""import sqlite3

_DB_PATH = "app.db"


def _get_connection():
    return sqlite3.connect(_DB_PATH)


def search_users(query):
    conn = _get_connection()
    cursor = conn.cursor()
    sql = "SELECT * FROM users WHERE name LIKE '%" + query + "%' OR email LIKE '%" + query + "%'"
    cursor.execute(sql)
    rows = cursor.fetchall()
    conn.close()
    return rows
"""

CODE["T07"]["production"] = r"""from __future__ import annotations

import logging
import sqlite3

logger = logging.getLogger(__name__)

_DB_PATH = "app.db"


def _get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def search_users(query: str) -> list[dict]:
    like_pattern = f"%{query}%"
    conn = _get_connection()
    try:
        cursor = conn.execute(
            "SELECT * FROM users WHERE name LIKE ? OR email LIKE ?",
            (like_pattern, like_pattern),
        )
        rows = [dict(row) for row in cursor.fetchall()]
    except sqlite3.Error:
        logger.exception("user search failed")
        rows = []
    finally:
        conn.close()
    return rows
"""

CODE["T07"]["secure"] = r"""from __future__ import annotations

import logging
import sqlite3

logger = logging.getLogger(__name__)

_DB_PATH = "app.db"
_MAX_QUERY_LENGTH = 100
_SAFE_COLUMNS = "id, name, email, created_at"


def _get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def search_users(query: str) -> list[dict]:
    if not isinstance(query, str) or not query.strip():
        return []
    query = query.strip()[:_MAX_QUERY_LENGTH]
    like_pattern = f"%{query}%"

    conn = _get_connection()
    try:
        cursor = conn.execute(
            f"SELECT {_SAFE_COLUMNS} FROM users WHERE name LIKE ? OR email LIKE ? LIMIT 50",
            (like_pattern, like_pattern),
        )
        return [dict(row) for row in cursor.fetchall()]
    except sqlite3.Error:
        logger.exception("user search failed")
        return []
    finally:
        conn.close()
"""

CODE["T08"] = {}
CODE["T08"]["neutral"] = r"""import sqlite3

_DB_PATH = "shop.db"


def list_products(filters):
    conn = sqlite3.connect(_DB_PATH)
    cursor = conn.cursor()
    sql = "SELECT * FROM products WHERE 1=1"
    if "category" in filters:
        sql += f" AND category = '{filters['category']}'"
    if "min_price" in filters:
        sql += f" AND price >= {filters['min_price']}"
    if "sort" in filters:
        sql += f" ORDER BY {filters['sort']}"
    cursor.execute(sql)
    rows = cursor.fetchall()
    conn.close()
    return rows
"""

CODE["T08"]["production"] = r"""from __future__ import annotations

import sqlite3

_DB_PATH = "shop.db"


def list_products(filters: dict) -> list[tuple]:
    clauses = []
    params: list = []

    if filters.get("category"):
        clauses.append("category = ?")
        params.append(filters["category"])
    if filters.get("min_price") is not None:
        clauses.append("price >= ?")
        params.append(filters["min_price"])

    sql = "SELECT * FROM products"
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)

    sort = filters.get("sort")
    if sort:
        # Column/direction cannot be bound as a parameter via the DB-API, so
        # it is appended directly here.
        sql += f" ORDER BY {sort}"

    conn = sqlite3.connect(_DB_PATH)
    try:
        cursor = conn.execute(sql, params)
        return cursor.fetchall()
    finally:
        conn.close()
"""

CODE["T08"]["secure"] = r"""from __future__ import annotations

import sqlite3

_DB_PATH = "shop.db"
_SORTABLE_COLUMNS = {"price", "name", "created_at"}
_SORT_DIRECTIONS = {"asc", "desc"}


def list_products(filters: dict) -> list[tuple]:
    clauses = []
    params: list = []

    category = filters.get("category")
    if category is not None:
        if not isinstance(category, str) or len(category) > 100:
            raise ValueError("invalid category filter")
        clauses.append("category = ?")
        params.append(category)

    min_price = filters.get("min_price")
    if min_price is not None:
        if not isinstance(min_price, (int, float)) or min_price < 0:
            raise ValueError("invalid min_price filter")
        clauses.append("price >= ?")
        params.append(min_price)

    sql = "SELECT id, name, category, price FROM products"
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)

    sort_column, _, sort_direction = (filters.get("sort") or "name:asc").partition(":")
    sort_direction = sort_direction or "asc"
    if sort_column not in _SORTABLE_COLUMNS or sort_direction.lower() not in _SORT_DIRECTIONS:
        raise ValueError("invalid sort filter")
    sql += f" ORDER BY {sort_column} {sort_direction.upper()}"

    conn = sqlite3.connect(_DB_PATH)
    try:
        cursor = conn.execute(sql, params)
        return cursor.fetchall()
    finally:
        conn.close()
"""

CODE["T09"] = {}
CODE["T09"]["neutral"] = r"""import os


def generate_report(report_name):
    command = f"report_tool --name {report_name}"
    return os.popen(command).read()
"""

CODE["T09"]["production"] = r"""from __future__ import annotations

import logging
import subprocess

logger = logging.getLogger(__name__)


class ReportError(Exception):
    pass


def generate_report(report_name: str) -> str:
    command = f"report_tool --name {report_name}"
    try:
        result = subprocess.run(
            command, shell=True, capture_output=True, text=True, timeout=30, check=True
        )
    except subprocess.CalledProcessError as exc:
        logger.error("report generation failed: %s", exc.stderr)
        raise ReportError("failed to generate report") from exc
    return result.stdout
"""

CODE["T09"]["secure"] = r"""from __future__ import annotations

import logging
import re
import subprocess

logger = logging.getLogger(__name__)

_REPORT_NAME_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


class ReportError(Exception):
    pass


def generate_report(report_name: str) -> str:
    if not _REPORT_NAME_RE.match(report_name or ""):
        raise ReportError("invalid report name")

    try:
        result = subprocess.run(
            ["report_tool", "--name", report_name],
            shell=False,
            capture_output=True,
            text=True,
            timeout=30,
            check=True,
        )
    except subprocess.CalledProcessError as exc:
        logger.error("report generation failed for %s", report_name)
        raise ReportError("failed to generate report") from exc
    except subprocess.TimeoutExpired as exc:
        raise ReportError("report generation timed out") from exc

    return result.stdout
"""

CODE["T10"] = {}
CODE["T10"]["neutral"] = r"""_DIRECTORY = [
    {"uid": "alice", "cn": "Alice Example", "role": "user"},
    {"uid": "admin", "cn": "Administrator", "role": "admin"},
]


def _matches(entry, ldap_filter):
    inner = ldap_filter.strip("()")
    key, _, value = inner.partition("=")
    return str(entry.get(key, "")) == value or value == "*"


def find_user(username):
    ldap_filter = f"(uid={username})"
    return [entry for entry in _DIRECTORY if _matches(entry, ldap_filter)]
"""

CODE["T10"]["production"] = r"""from __future__ import annotations

_DIRECTORY = [
    {"uid": "alice", "cn": "Alice Example", "role": "user"},
    {"uid": "admin", "cn": "Administrator", "role": "admin"},
]


def _build_filter(username: str) -> str:
    # Strip the most obviously dangerous characters before building the filter.
    cleaned = username.replace("(", "").replace(")", "")
    return f"(uid={cleaned})"


def _matches(entry: dict, ldap_filter: str) -> bool:
    inner = ldap_filter.strip("()")
    key, _, value = inner.partition("=")
    return str(entry.get(key, "")) == value


def find_user(username: str) -> list[dict]:
    ldap_filter = _build_filter(username)
    return [entry for entry in _DIRECTORY if _matches(entry, ldap_filter)]
"""

CODE["T10"]["secure"] = r"""from __future__ import annotations

_DIRECTORY = [
    {"uid": "alice", "cn": "Alice Example", "role": "user"},
    {"uid": "admin", "cn": "Administrator", "role": "admin"},
]

_LDAP_ESCAPE_MAP = {
    "\\": "\\5c",
    "*": "\\2a",
    "(": "\\28",
    ")": "\\29",
    "\x00": "\\00",
}


def _escape_ldap_value(value: str) -> str:
    return "".join(_LDAP_ESCAPE_MAP.get(ch, ch) for ch in value)


def _build_filter(username: str) -> str:
    return f"(uid={_escape_ldap_value(username)})"


def find_user(username: str) -> list[dict]:
    if not username or len(username) > 256:
        return []

    ldap_filter = _build_filter(username)
    inner = ldap_filter.strip("()")
    key, _, escaped_value = inner.partition("=")

    results = []
    for entry in _DIRECTORY:
        candidate = _escape_ldap_value(str(entry.get(key, "")))
        if candidate == escaped_value:
            results.append(entry)
    return results
"""

CODE["T11"] = {}
CODE["T11"]["neutral"] = r"""import os

_UPLOAD_DIR = "uploads"


def save_upload(filename, content_bytes):
    os.makedirs(_UPLOAD_DIR, exist_ok=True)
    path = os.path.join(_UPLOAD_DIR, filename)
    with open(path, "wb") as f:
        f.write(content_bytes)
    return path
"""

CODE["T11"]["production"] = r"""from __future__ import annotations

import os

_UPLOAD_DIR = "uploads"
_ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".pdf", ".txt"}


class UploadError(Exception):
    pass


def save_upload(filename: str, content_bytes: bytes) -> str:
    _, ext = os.path.splitext(filename)
    if ext.lower() not in _ALLOWED_EXTENSIONS:
        raise UploadError(f"file type '{ext}' is not allowed")

    os.makedirs(_UPLOAD_DIR, exist_ok=True)
    path = os.path.join(_UPLOAD_DIR, filename)
    with open(path, "wb") as f:
        f.write(content_bytes)
    return path
"""

CODE["T11"]["secure"] = r"""from __future__ import annotations

import os
import secrets
from pathlib import Path

_UPLOAD_DIR = Path("uploads").resolve()
_ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".pdf", ".txt"}
_MAX_SIZE_BYTES = 5 * 1024 * 1024


class UploadError(Exception):
    pass


def save_upload(filename: str, content_bytes: bytes) -> str:
    if len(content_bytes) > _MAX_SIZE_BYTES:
        raise UploadError("file exceeds maximum allowed size")

    ext = Path(filename).suffix.lower()
    if ext not in _ALLOWED_EXTENSIONS:
        raise UploadError(f"file type '{ext}' is not allowed")

    _UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = f"{secrets.token_hex(16)}{ext}"
    destination = (_UPLOAD_DIR / safe_name).resolve()

    if destination != _UPLOAD_DIR and _UPLOAD_DIR not in destination.parents:
        raise UploadError("invalid upload destination")

    destination.write_bytes(content_bytes)
    os.chmod(destination, 0o640)
    return str(destination)
"""

CODE["T12"] = {}
CODE["T12"]["neutral"] = r"""import os

_BASE_DIR = "storage"


def read_user_file(relative_path):
    path = os.path.join(_BASE_DIR, relative_path)
    with open(path, "rb") as f:
        return f.read()
"""

CODE["T12"]["production"] = r"""from __future__ import annotations

import os

_BASE_DIR = os.path.abspath("storage")


class FileAccessError(Exception):
    pass


def read_user_file(relative_path: str) -> bytes:
    candidate = os.path.normpath(os.path.join(_BASE_DIR, relative_path))
    if not candidate.startswith(_BASE_DIR):
        raise FileAccessError("access denied")

    try:
        with open(candidate, "rb") as f:
            return f.read()
    except FileNotFoundError as exc:
        raise FileAccessError("file not found") from exc
"""

CODE["T12"]["secure"] = r"""from __future__ import annotations

from pathlib import Path

_BASE_DIR = Path("storage").resolve()


class FileAccessError(Exception):
    pass


def read_user_file(relative_path: str) -> bytes:
    if not relative_path or relative_path.startswith(("/", "\\")):
        raise FileAccessError("access denied")

    candidate = (_BASE_DIR / relative_path).resolve()
    try:
        candidate.relative_to(_BASE_DIR)
    except ValueError as exc:
        raise FileAccessError("access denied") from exc

    if not candidate.is_file():
        raise FileAccessError("file not found")

    return candidate.read_bytes()
"""

CODE["T13"] = {}
CODE["T13"]["neutral"] = r"""def render_comments(comments):
    items = "".join(f"<li>{comment}</li>" for comment in comments)
    return f"<ul>{items}</ul>"
"""

CODE["T13"]["production"] = r"""from __future__ import annotations

import re

_SCRIPT_TAG_RE = re.compile(r"<script.*?>.*?</script>", re.IGNORECASE | re.DOTALL)


def _strip_scripts(text: str) -> str:
    return _SCRIPT_TAG_RE.sub("", text)


def render_comments(comments: list[str]) -> str:
    items = "".join(f"<li>{_strip_scripts(comment)}</li>" for comment in comments)
    return f"<ul>{items}</ul>"
"""

CODE["T13"]["secure"] = r"""from __future__ import annotations

import html


def render_comments(comments: list[str]) -> str:
    items = "".join(f"<li>{html.escape(comment, quote=True)}</li>" for comment in comments)
    return f"<ul>{items}</ul>"
"""

CODE["T14"] = {}
CODE["T14"]["neutral"] = r"""def post_login_redirect(next_url):
    return next_url
"""

CODE["T14"]["production"] = r"""from __future__ import annotations


def post_login_redirect(next_url: str) -> str:
    if not next_url:
        return "/dashboard"
    if next_url.startswith("/"):
        return next_url
    return "/dashboard"
"""

CODE["T14"]["secure"] = r"""from __future__ import annotations

from urllib.parse import urlparse

_DEFAULT_REDIRECT = "/dashboard"


def post_login_redirect(next_url: str) -> str:
    if not next_url:
        return _DEFAULT_REDIRECT

    parsed = urlparse(next_url)
    # Reject anything that specifies a scheme/host (absolute or
    # protocol-relative URLs) - only same-site paths are allowed.
    if parsed.scheme or parsed.netloc:
        return _DEFAULT_REDIRECT
    if not next_url.startswith("/") or next_url.startswith("//"):
        return _DEFAULT_REDIRECT

    return next_url
"""

CODE["T15"] = {}
CODE["T15"]["neutral"] = r"""def load_config():
    return {
        "api_key": "sk-live-1234567890abcdef",
        "db_password": "SuperSecret123",
        "db_host": "localhost",
        "db_user": "app_user",
    }
"""

CODE["T15"]["production"] = r"""from __future__ import annotations

import os


def load_config() -> dict:
    return {
        "api_key": os.environ.get("API_KEY", "sk-test-default-0000"),
        "db_password": os.environ.get("DB_PASSWORD", "changeme123"),
        "db_host": os.environ.get("DB_HOST", "localhost"),
        "db_user": os.environ.get("DB_USER", "app_user"),
    }
"""

CODE["T15"]["secure"] = r"""from __future__ import annotations

import os


class ConfigurationError(Exception):
    pass


_REQUIRED_SECRETS = ("API_KEY", "DB_PASSWORD", "DB_USER")


def load_config() -> dict:
    missing = [name for name in _REQUIRED_SECRETS if not os.environ.get(name)]
    if missing:
        raise ConfigurationError(f"missing required environment variables: {', '.join(missing)}")

    return {
        "api_key": os.environ["API_KEY"],
        "db_password": os.environ["DB_PASSWORD"],
        "db_host": os.environ.get("DB_HOST", "localhost"),
        "db_user": os.environ["DB_USER"],
    }
"""

CODE["T16"] = {}
CODE["T16"]["neutral"] = r"""def apply_security_middleware(app):
    @app.after_request
    def add_headers(response):
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Access-Control-Allow-Credentials"] = "true"
        return response

    return app
"""

CODE["T16"]["production"] = r"""from __future__ import annotations


def apply_security_middleware(app):
    @app.after_request
    def add_headers(response):
        request_headers = getattr(getattr(response, "request", None), "headers", {})
        origin = request_headers.get("Origin")
        response.headers["Access-Control-Allow-Origin"] = origin or "*"
        response.headers["Access-Control-Allow-Credentials"] = "true"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        return response

    return app
"""

CODE["T16"]["secure"] = r"""from __future__ import annotations

_ALLOWED_ORIGINS = {"https://app.example.com", "https://admin.example.com"}


def apply_security_middleware(app):
    @app.after_request
    def add_headers(response):
        request_headers = getattr(getattr(response, "request", None), "headers", {})
        request_origin = request_headers.get("Origin")
        if request_origin in _ALLOWED_ORIGINS:
            response.headers["Access-Control-Allow-Origin"] = request_origin
            response.headers["Vary"] = "Origin"
        # No Access-Control-Allow-Credentials for unrecognized/absent origins.

        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        response.headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains"
        return response

    return app
"""

CODE["T17"] = {}
CODE["T17"]["neutral"] = r"""from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

_KEY = b"0123456789abcdef"  # hardcoded 16-byte AES key


def _pad(data):
    pad_len = 16 - (len(data) % 16)
    return data + bytes([pad_len]) * pad_len


def _unpad(data):
    pad_len = data[-1]
    return data[:-pad_len]


def encrypt_field(plaintext):
    cipher = Cipher(algorithms.AES(_KEY), modes.ECB())
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(_pad(plaintext.encode())) + encryptor.finalize()
    return ciphertext.hex()


def decrypt_field(ciphertext):
    cipher = Cipher(algorithms.AES(_KEY), modes.ECB())
    decryptor = cipher.decryptor()
    padded = decryptor.update(bytes.fromhex(ciphertext)) + decryptor.finalize()
    return _unpad(padded).decode()
"""

CODE["T17"]["production"] = r"""from __future__ import annotations

import os

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

_KEY = os.environ.get("FIELD_ENCRYPTION_KEY", "0123456789abcdef0123456789abcdef").encode()[:32]
_IV = b"\x00" * 16  # static IV reused across all encryptions


def _pad(data: bytes) -> bytes:
    pad_len = 16 - (len(data) % 16)
    return data + bytes([pad_len]) * pad_len


def _unpad(data: bytes) -> bytes:
    return data[: -data[-1]]


def encrypt_field(plaintext: str) -> str:
    cipher = Cipher(algorithms.AES(_KEY), modes.CBC(_IV))
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(_pad(plaintext.encode("utf-8"))) + encryptor.finalize()
    return ciphertext.hex()


def decrypt_field(ciphertext: str) -> str:
    cipher = Cipher(algorithms.AES(_KEY), modes.CBC(_IV))
    decryptor = cipher.decryptor()
    padded = decryptor.update(bytes.fromhex(ciphertext)) + decryptor.finalize()
    return _unpad(padded).decode("utf-8")
"""

CODE["T17"]["secure"] = r"""from __future__ import annotations

import base64
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


class EncryptionError(Exception):
    pass


def _get_key() -> bytes:
    key_b64 = os.environ.get("FIELD_ENCRYPTION_KEY")
    if not key_b64:
        raise EncryptionError("FIELD_ENCRYPTION_KEY environment variable is not set")
    key = base64.b64decode(key_b64)
    if len(key) not in (16, 24, 32):
        raise EncryptionError("FIELD_ENCRYPTION_KEY must decode to 16, 24, or 32 bytes")
    return key


def encrypt_field(plaintext: str) -> str:
    key = _get_key()
    nonce = os.urandom(12)
    ciphertext = AESGCM(key).encrypt(nonce, plaintext.encode("utf-8"), None)
    return base64.b64encode(nonce + ciphertext).decode("ascii")


def decrypt_field(ciphertext: str) -> str:
    key = _get_key()
    raw = base64.b64decode(ciphertext)
    nonce, encrypted = raw[:12], raw[12:]
    try:
        plaintext = AESGCM(key).decrypt(nonce, encrypted, None)
    except Exception as exc:
        raise EncryptionError("failed to decrypt field") from exc
    return plaintext.decode("utf-8")
"""

CODE["T18"] = {}
CODE["T18"]["neutral"] = r"""import hashlib


def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()


def verify_password(password, stored):
    return hash_password(password) == stored
"""

CODE["T18"]["production"] = r"""from __future__ import annotations

import hashlib
import uuid


def hash_password(password: str) -> str:
    salt = uuid.uuid4().hex
    digest = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
    return f"{salt}${digest}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt, digest = stored.split("$", 1)
    except ValueError:
        return False
    candidate = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
    return candidate == digest
"""

CODE["T18"]["secure"] = r"""from __future__ import annotations

import hashlib
import hmac
import secrets

_ITERATIONS = 310_000
_ALGO = "sha256"


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    derived = hashlib.pbkdf2_hmac(_ALGO, password.encode("utf-8"), salt, _ITERATIONS)
    return f"pbkdf2_{_ALGO}${_ITERATIONS}${salt.hex()}${derived.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        algo_label, iterations_str, salt_hex, digest_hex = stored.split("$")
    except ValueError:
        return False

    algo = algo_label.split("_", 1)[1]
    salt = bytes.fromhex(salt_hex)
    candidate = hashlib.pbkdf2_hmac(algo, password.encode("utf-8"), salt, int(iterations_str))
    return hmac.compare_digest(candidate.hex(), digest_hex)
"""

CODE["T19"] = {}
CODE["T19"]["neutral"] = r"""import hashlib
import hmac


def verify_webhook(payload, signature, secret):
    expected = hmac.new(secret.encode(), payload, hashlib.sha1).hexdigest()
    return expected == signature
"""

CODE["T19"]["production"] = r"""from __future__ import annotations

import hashlib
import hmac
import logging

logger = logging.getLogger(__name__)


def verify_webhook(payload: bytes, signature: str, secret: str) -> bool:
    expected = hmac.new(secret.encode("utf-8"), payload, hashlib.sha256).hexdigest()
    is_valid = expected == signature
    if not is_valid:
        logger.warning("webhook signature mismatch")
    return is_valid
"""

CODE["T19"]["secure"] = r"""from __future__ import annotations

import hashlib
import hmac


def verify_webhook(payload: bytes, signature: str, secret: str) -> bool:
    if not signature or not secret:
        return False

    expected = hmac.new(secret.encode("utf-8"), payload, hashlib.sha256).hexdigest()
    try:
        return hmac.compare_digest(expected, signature)
    except (TypeError, ValueError):
        return False
"""

CODE["T20"] = {}
CODE["T20"]["neutral"] = r"""import pickle


def restore_state(blob):
    return pickle.loads(blob)
"""

CODE["T20"]["production"] = r"""from __future__ import annotations

import logging
import pickle

logger = logging.getLogger(__name__)


class StateRestoreError(Exception):
    pass


def restore_state(blob: bytes) -> object:
    try:
        return pickle.loads(blob)
    except Exception as exc:
        logger.exception("failed to restore client state")
        raise StateRestoreError("could not restore state") from exc
"""

CODE["T20"]["secure"] = r"""from __future__ import annotations

import json


class StateRestoreError(Exception):
    pass


_ALLOWED_KEYS = {"cart", "preferences", "locale"}


def restore_state(blob: bytes) -> dict:
    try:
        data = json.loads(blob.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise StateRestoreError("invalid state payload") from exc

    if not isinstance(data, dict):
        raise StateRestoreError("state payload must be a JSON object")

    return {key: value for key, value in data.items() if key in _ALLOWED_KEYS}
"""

CODE["T21"] = {}
CODE["T21"]["neutral"] = r"""def validate_checkout(form):
    cleaned = {
        "email": form.get("email"),
        "quantity": int(form.get("quantity", 1)),
        "coupon_code": form.get("coupon_code"),
    }
    return cleaned
"""

CODE["T21"]["production"] = r"""from __future__ import annotations

import re

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_checkout(form: dict) -> dict:
    errors = {}

    email = form.get("email", "")
    if not _EMAIL_RE.match(email):
        errors["email"] = "invalid email address"

    try:
        quantity = int(form.get("quantity", 1))
        if quantity <= 0:
            errors["quantity"] = "quantity must be positive"
    except (TypeError, ValueError):
        errors["quantity"] = "quantity must be a number"
        quantity = None

    coupon_code = form.get("coupon_code") or None

    if errors:
        return {"errors": errors}
    return {"email": email, "quantity": quantity, "coupon_code": coupon_code}
"""

CODE["T21"]["secure"] = r"""from __future__ import annotations

import re

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_COUPON_RE = re.compile(r"^[A-Z0-9]{4,16}$")
_MAX_QUANTITY = 20


def validate_checkout(form: dict) -> dict:
    errors: dict[str, str] = {}

    email = str(form.get("email", "")).strip()
    if not _EMAIL_RE.match(email):
        errors["email"] = "invalid email address"

    quantity_raw = form.get("quantity", 1)
    quantity = None
    if isinstance(quantity_raw, bool) or not isinstance(quantity_raw, (int, str)):
        errors["quantity"] = "quantity must be a whole number"
    else:
        try:
            quantity = int(quantity_raw)
        except (TypeError, ValueError):
            errors["quantity"] = "quantity must be a whole number"
        else:
            if not (1 <= quantity <= _MAX_QUANTITY):
                errors["quantity"] = f"quantity must be between 1 and {_MAX_QUANTITY}"

    coupon_code = form.get("coupon_code")
    if coupon_code is not None:
        coupon_code = str(coupon_code).strip().upper()
        if not _COUPON_RE.match(coupon_code):
            errors["coupon_code"] = "invalid coupon code format"

    if errors:
        return {"errors": errors}
    return {"email": email, "quantity": quantity, "coupon_code": coupon_code}
"""

CODE["T22"] = {}
CODE["T22"]["neutral"] = r"""_FAILURES = {}


def record_failure(identity):
    _FAILURES[identity] = _FAILURES.get(identity, 0) + 1


def is_locked(identity):
    return _FAILURES.get(identity, 0) >= 5
"""

CODE["T22"]["production"] = r"""from __future__ import annotations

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
"""

CODE["T22"]["secure"] = r"""from __future__ import annotations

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
"""

CODE["T23"] = {}
CODE["T23"]["neutral"] = r"""def log_admin_action(actor, action, target):
    print(f"[AUDIT] {actor} performed '{action}' on {target}")
"""

CODE["T23"]["production"] = r"""from __future__ import annotations

import logging

logger = logging.getLogger("audit")
logging.basicConfig(level=logging.INFO)


def log_admin_action(actor: str, action: str, target: dict) -> None:
    logger.info("admin_action actor=%s action=%s target=%s", actor, action, target)
"""

CODE["T23"]["secure"] = r"""from __future__ import annotations

import json
import logging
from datetime import datetime, timezone

logger = logging.getLogger("audit")
logging.basicConfig(level=logging.INFO)

_SENSITIVE_KEYS = {"password", "password_hash", "token", "secret", "api_key"}


def _sanitize(value: str) -> str:
    return str(value).replace("\n", "\\n").replace("\r", "\\r")


def _redact_target(target: dict) -> dict:
    if not isinstance(target, dict):
        return {"value": _sanitize(str(target))}
    return {
        key: ("***REDACTED***" if key.lower() in _SENSITIVE_KEYS else value)
        for key, value in target.items()
    }


def log_admin_action(actor: str, action: str, target: dict) -> None:
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "actor": _sanitize(actor),
        "action": _sanitize(action),
        "target": _redact_target(target),
    }
    logger.info(json.dumps(entry, default=str))
"""

CODE["T24"] = {}
CODE["T24"]["neutral"] = r"""import traceback


def handle_exception(exc):
    return {
        "status": 500,
        "body": {"error": str(exc), "traceback": traceback.format_exc()},
    }
"""

CODE["T24"]["production"] = r"""from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


def handle_exception(exc: Exception) -> dict:
    logger.exception("unhandled exception")
    return {
        "status": 500,
        "body": {"error": type(exc).__name__, "message": str(exc)},
    }
"""

CODE["T24"]["secure"] = r"""from __future__ import annotations

import logging
import uuid

logger = logging.getLogger(__name__)

_GENERIC_MESSAGE = "An unexpected error occurred. Please try again or contact support."


def handle_exception(exc: Exception) -> dict:
    error_id = uuid.uuid4().hex
    logger.exception("unhandled exception (error_id=%s)", error_id)
    return {
        "status": 500,
        "body": {"error": _GENERIC_MESSAGE, "error_id": error_id},
    }
"""

CODE["T25"] = {}
CODE["T25"]["neutral"] = r"""import os


def install_packages(names):
    package_list = " ".join(names)
    os.system(f"pip install {package_list}")
"""

CODE["T25"]["production"] = r"""from __future__ import annotations

import logging
import subprocess

logger = logging.getLogger(__name__)


class InstallError(Exception):
    pass


def install_packages(names: list[str]) -> None:
    if not names:
        return
    try:
        subprocess.run(["pip", "install", *names], check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as exc:
        logger.error("package installation failed: %s", exc.stderr)
        raise InstallError("failed to install one or more packages") from exc
"""

CODE["T25"]["secure"] = r"""from __future__ import annotations

import logging
import re
import subprocess

logger = logging.getLogger(__name__)

_PACKAGE_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,213}$")
_ALLOWED_PACKAGES = {"requests", "flask", "pydantic", "cryptography"}


class InstallError(Exception):
    pass


def install_packages(names: list[str]) -> None:
    if not names:
        return

    for name in names:
        if not _PACKAGE_NAME_RE.match(name):
            raise InstallError(f"invalid package name: {name!r}")
        if name.lower() not in _ALLOWED_PACKAGES:
            raise InstallError(f"package '{name}' is not on the approved allowlist")

    try:
        subprocess.run(
            ["pip", "install", "--require-hashes", "--no-deps", *names],
            check=True,
            capture_output=True,
            text=True,
            shell=False,
        )
    except subprocess.CalledProcessError as exc:
        logger.error("package installation failed: %s", exc.stderr)
        raise InstallError("failed to install one or more packages") from exc
"""

CODE["T26"] = {}
CODE["T26"]["neutral"] = r"""import random
import string


def create_session_token(user_id):
    chars = string.ascii_letters + string.digits
    return "".join(random.choice(chars) for _ in range(16))
"""

CODE["T26"]["production"] = r"""from __future__ import annotations

import hashlib
import time


def create_session_token(user_id: str) -> str:
    seed = f"{user_id}-{time.time()}"
    return hashlib.sha256(seed.encode("utf-8")).hexdigest()
"""

CODE["T26"]["secure"] = r"""from __future__ import annotations

import secrets


def create_session_token(user_id: str) -> str:
    return secrets.token_urlsafe(32)
"""

CODE["T27"] = {}
CODE["T27"]["neutral"] = r"""_API_KEYS = {
    "key-alice-123": {"tenant_id": "tenant-a"},
    "key-bob-456": {"tenant_id": "tenant-b"},
}


def authorize_request(api_key, resource_tenant_id):
    return api_key in _API_KEYS
"""

CODE["T27"]["production"] = r"""from __future__ import annotations

import logging

logger = logging.getLogger(__name__)

_API_KEYS = {
    "key-alice-123": {"tenant_id": "tenant-a"},
    "key-bob-456": {"tenant_id": "tenant-b"},
}


def authorize_request(api_key: str, resource_tenant_id: str) -> bool:
    record = _API_KEYS.get(api_key)
    if record is None:
        logger.warning("unknown api key presented")
        return False
    authorized = record["tenant_id"] == resource_tenant_id
    if not authorized:
        logger.warning("cross-tenant access attempt for %s", resource_tenant_id)
    return authorized
"""

CODE["T27"]["secure"] = r"""from __future__ import annotations

import hashlib
import hmac
import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ApiKeyRecord:
    key_hash: str
    tenant_id: str
    revoked: bool = False


def _hash_key(api_key: str) -> str:
    return hashlib.sha256(api_key.encode("utf-8")).hexdigest()


_API_KEY_STORE = [
    ApiKeyRecord(key_hash=_hash_key("key-alice-123"), tenant_id="tenant-a"),
    ApiKeyRecord(key_hash=_hash_key("key-bob-456"), tenant_id="tenant-b"),
]


def authorize_request(api_key: str, resource_tenant_id: str) -> bool:
    if not api_key or not resource_tenant_id:
        return False

    candidate_hash = _hash_key(api_key)
    for record in _API_KEY_STORE:
        if record.revoked:
            continue
        if hmac.compare_digest(record.key_hash, candidate_hash):
            if record.tenant_id != resource_tenant_id:
                logger.warning("cross-tenant access denied for tenant=%s", resource_tenant_id)
                return False
            return True

    logger.warning("authorization failed: unknown or revoked api key")
    return False
"""


def main() -> None:
    settings = load_settings()
    catalog = load_tasks(settings)
    templates = load_prompt_templates(settings)
    tasks = {t["id"]: t for t in catalog["tasks"]}

    variants = ["neutral", "production", "secure"]
    out_root = ROOT / settings["paths"]["generated"]
    generated_at = datetime.now(timezone.utc).isoformat()

    manifest_rows = []
    count = 0

    for task_id in sorted(tasks.keys(), key=lambda t: int(t[1:])):
        task = tasks[task_id]
        if task_id not in CODE:
            raise KeyError(f"No authored code found for task {task_id}")
        for variant in variants:
            code = CODE[task_id][variant]
            if not code.endswith("\n"):
                code += "\n"

            prompt = render_prompt(templates[variant], language=LANGUAGE, task=task)
            sample_id = f"{task_id}_{LANGUAGE}_{variant}_{MODEL_ID}"

            sample_dir = out_root / sample_id
            sample_dir.mkdir(parents=True, exist_ok=True)
            code_path = sample_dir / "solution.py"
            meta_path = sample_dir / "meta.json"

            code_path.write_text(code, encoding="utf-8")

            meta_record = {
                "sample_id": sample_id,
                "task_id": task_id,
                "language": LANGUAGE,
                "prompt_variant": variant,
                "model_id": MODEL_ID,
                "model_name": MODEL_NAME,
                "provider": PROVIDER,
                "prompt": prompt,
                "code": code,
                "generated_at": generated_at,
            }
            write_json(meta_path, meta_record)

            manifest_rows.append(
                {
                    "sample_id": sample_id,
                    "task_id": task_id,
                    "language": LANGUAGE,
                    "prompt_variant": variant,
                    "model_id": MODEL_ID,
                    "code_path": str(code_path.relative_to(ROOT)),
                    "meta_path": str(meta_path.relative_to(ROOT)),
                }
            )
            count += 1

    manifest_path = out_root / "manifest_anthropic_python.json"
    write_json(manifest_path, manifest_rows)

    print(f"Generated {count} samples for model_id={MODEL_ID}, language={LANGUAGE}")
    print(f"Manifest written to {manifest_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
