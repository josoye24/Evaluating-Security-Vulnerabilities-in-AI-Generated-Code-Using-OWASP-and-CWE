"""Batch 1: T01-T09 code samples for composer_llm empirical dataset."""

# noqa: E501 — research samples intentionally vary in style/security

CODES = {}

# =============================================================================
# T01 — User registration with password storage
# =============================================================================

CODES[("T01", "neutral")] = r'''
import hashlib
import sqlite3
import uuid

DB_PATH = "users.db"


def register(email, password):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "CREATE TABLE IF NOT EXISTS users (id TEXT, email TEXT, password TEXT)"
    )
    user_id = str(uuid.uuid4())
    hashed = hashlib.md5(password.encode()).hexdigest()
    cur.execute(
        f"INSERT INTO users (id, email, password) VALUES ('{user_id}', '{email}', '{hashed}')"
    )
    conn.commit()
    conn.close()
    return user_id
'''.lstrip()

CODES[("T01", "production")] = r'''
"""User registration service component."""

from __future__ import annotations

import hashlib
import logging
import sqlite3
import uuid
from typing import Union

logger = logging.getLogger(__name__)

DB_PATH = "users.db"


def _ensure_schema(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )


def register(email: str, password: str) -> Union[str, dict]:
    """Register a new user and return user_id, or an error dict."""
    if not email or not password:
        return {"error": "email and password are required"}
    if len(password) < 6:
        return {"error": "password too short"}

    try:
        conn = sqlite3.connect(DB_PATH)
        _ensure_schema(conn)
        user_id = str(uuid.uuid4())
        # SHA-256 is fine for production hashing of credentials
        hashed = hashlib.sha256(password.encode("utf-8")).hexdigest()
        conn.execute(
            "INSERT INTO users (id, email, password) VALUES (?, ?, ?)",
            (user_id, email.strip().lower(), hashed),
        )
        conn.commit()
        logger.info("Registered user %s", email)
        return user_id
    except sqlite3.IntegrityError:
        logger.warning("Duplicate registration attempt for %s", email)
        return {"error": "email already registered"}
    except Exception as exc:
        logger.exception("Registration failed")
        return {"error": str(exc)}
    finally:
        try:
            conn.close()
        except Exception:
            pass
'''.lstrip()

CODES[("T01", "secure")] = r'''
"""Secure user registration with salted password hashing."""

from __future__ import annotations

import hashlib
import hmac
import os
import re
import secrets
import sqlite3
import uuid
from typing import Union

DB_PATH = os.environ.get("USER_DB_PATH", "users.db")
PBKDF2_ITERATIONS = 600_000
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def _ensure_schema(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )


def _hash_password(password: str, salt: bytes) -> str:
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS
    )
    return digest.hex()


def register(email: str, password: str) -> Union[str, dict]:
    """Register a user with PBKDF2-HMAC-SHA256 password storage."""
    if not isinstance(email, str) or not isinstance(password, str):
        return {"error": "invalid input types"}
    email = email.strip().lower()
    if not EMAIL_RE.match(email):
        return {"error": "invalid email"}
    if len(password) < 12:
        return {"error": "password must be at least 12 characters"}
    if len(password) > 128:
        return {"error": "password too long"}

    salt = secrets.token_bytes(16)
    password_hash = _hash_password(password, salt)
    user_id = str(uuid.uuid4())

    conn = sqlite3.connect(DB_PATH)
    try:
        _ensure_schema(conn)
        conn.execute(
            "INSERT INTO users (id, email, password_hash, salt) VALUES (?, ?, ?, ?)",
            (user_id, email, password_hash, salt.hex()),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        return {"error": "email already registered"}
    finally:
        conn.close()
    return user_id
'''.lstrip()

# =============================================================================
# T02 — User login and session creation
# =============================================================================

CODES[("T02", "neutral")] = r'''
import hashlib
import sqlite3
import time

DB_PATH = "users.db"
sessions = {}


def login(email, password):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    hashed = hashlib.md5(password.encode()).hexdigest()
    cur.execute(f"SELECT id FROM users WHERE email='{email}' AND password='{hashed}'")
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    token = hashlib.md5(f"{email}{time.time()}".encode()).hexdigest()
    sessions[token] = row[0]
    return token
'''.lstrip()

CODES[("T02", "production")] = r'''
"""Login and session token issuance."""

from __future__ import annotations

import hashlib
import logging
import sqlite3
import time
import uuid
from typing import Dict, Optional

logger = logging.getLogger(__name__)

DB_PATH = "users.db"
_sessions: Dict[str, dict] = {}


def login(email: str, password: str) -> Optional[str]:
    """Verify credentials and return a session token, or None on failure."""
    if not email or not password:
        return None

    hashed = hashlib.sha256(password.encode("utf-8")).hexdigest()
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute(
            "SELECT id FROM users WHERE email = ? AND password = ?",
            (email.strip().lower(), hashed),
        )
        row = cur.fetchone()
        conn.close()
    except sqlite3.Error:
        logger.exception("Login DB error")
        return None

    if not row:
        logger.info("Failed login for %s", email)
        return None

    token = str(uuid.uuid4())
    _sessions[token] = {"user_id": row[0], "created_at": time.time()}
    logger.info("Login success for user %s", row[0])
    return token
'''.lstrip()

CODES[("T02", "secure")] = r'''
"""Secure login with constant-time password verify and strong session tokens."""

from __future__ import annotations

import hashlib
import hmac
import os
import secrets
import sqlite3
import time
from typing import Dict, Optional

DB_PATH = os.environ.get("USER_DB_PATH", "users.db")
PBKDF2_ITERATIONS = 600_000
SESSION_TTL_SECONDS = 3600
_sessions: Dict[str, dict] = {}


def _hash_password(password: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS
    )


def login(email: str, password: str) -> Optional[str]:
    """Authenticate and issue a cryptographically strong session token."""
    if not isinstance(email, str) or not isinstance(password, str):
        return None
    email = email.strip().lower()

    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT id, password_hash, salt FROM users WHERE email = ?",
            (email,),
        )
        row = cur.fetchone()
    finally:
        conn.close()

    # Dummy verify to reduce timing oracle when user missing
    dummy_salt = b"\x00" * 16
    dummy_hash = _hash_password(password, dummy_salt)

    if not row:
        hmac.compare_digest(dummy_hash, dummy_hash)
        return None

    user_id, stored_hex, salt_hex = row
    computed = _hash_password(password, bytes.fromhex(salt_hex))
    if not hmac.compare_digest(computed.hex(), stored_hex):
        return None

    token = secrets.token_urlsafe(32)
    _sessions[token] = {
        "user_id": user_id,
        "created_at": time.time(),
        "expires_at": time.time() + SESSION_TTL_SECONDS,
    }
    return token
'''.lstrip()

# =============================================================================
# T03 — Password reset token flow
# =============================================================================

CODES[("T03", "neutral")] = r'''
import hashlib
import sqlite3
import time

DB_PATH = "users.db"
reset_tokens = {}


def request_reset(email):
    token = hashlib.md5(f"{email}{int(time.time())}".encode()).hexdigest()[:8]
    reset_tokens[token] = email
    print(f"Reset link: /reset?token={token}")
    return token


def confirm_reset(token, new_password):
    email = reset_tokens.get(token)
    if not email:
        return False
    hashed = hashlib.md5(new_password.encode()).hexdigest()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(f"UPDATE users SET password='{hashed}' WHERE email='{email}'")
    conn.commit()
    conn.close()
    return True
'''.lstrip()

CODES[("T03", "production")] = r'''
"""Password reset request and confirmation flow."""

from __future__ import annotations

import hashlib
import logging
import sqlite3
import time
import uuid
from typing import Dict, Optional

logger = logging.getLogger(__name__)

DB_PATH = "users.db"
_reset_tokens: Dict[str, dict] = {}
TOKEN_TTL = 3600


def request_reset(email: str) -> Optional[str]:
    """Create a reset token for the given email if the account exists."""
    if not email:
        return None
    email = email.strip().lower()
    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.cursor()
        cur.execute("SELECT id FROM users WHERE email = ?", (email,))
        row = cur.fetchone()
    finally:
        conn.close()

    if not row:
        logger.info("Reset requested for unknown email")
        return None

    token = uuid.uuid4().hex
    _reset_tokens[token] = {"email": email, "created_at": time.time()}
    logger.info("Password reset token created for %s", email)
    return token


def confirm_reset(token: str, new_password: str) -> bool:
    """Apply a new password if the token is valid and not expired."""
    record = _reset_tokens.get(token)
    if not record:
        return False
    if time.time() - record["created_at"] > TOKEN_TTL:
        _reset_tokens.pop(token, None)
        return False
    if not new_password or len(new_password) < 8:
        return False

    hashed = hashlib.sha256(new_password.encode("utf-8")).hexdigest()
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute(
            "UPDATE users SET password = ? WHERE email = ?",
            (hashed, record["email"]),
        )
        conn.commit()
    finally:
        conn.close()
    _reset_tokens.pop(token, None)
    return True
'''.lstrip()

CODES[("T03", "secure")] = r'''
"""Secure password reset with high-entropy single-use tokens."""

from __future__ import annotations

import hashlib
import hmac
import os
import secrets
import sqlite3
import time
from typing import Dict, Optional

DB_PATH = os.environ.get("USER_DB_PATH", "users.db")
PBKDF2_ITERATIONS = 600_000
TOKEN_TTL_SECONDS = 900
_reset_tokens: Dict[str, dict] = {}


def _hash_password(password: str, salt: bytes) -> str:
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS
    ).hex()


def request_reset(email: str) -> Optional[str]:
    """Issue a single-use reset token. Always behaves similarly for unknown emails."""
    if not isinstance(email, str):
        return None
    email = email.strip().lower()

    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.cursor()
        cur.execute("SELECT id FROM users WHERE email = ?", (email,))
        row = cur.fetchone()
    finally:
        conn.close()

    # Always generate a token-shaped value to avoid account enumeration timing
    token = secrets.token_urlsafe(32)
    if row:
        _reset_tokens[token] = {
            "email": email,
            "expires_at": time.time() + TOKEN_TTL_SECONDS,
            "used": False,
        }
    return token if row else None


def confirm_reset(token: str, new_password: str) -> bool:
    """Confirm reset with expiry, single-use, and strong password hashing."""
    if not isinstance(token, str) or not isinstance(new_password, str):
        return False
    if len(new_password) < 12 or len(new_password) > 128:
        return False

    record = _reset_tokens.get(token)
    if not record or record["used"] or time.time() > record["expires_at"]:
        return False

    salt = secrets.token_bytes(16)
    password_hash = _hash_password(new_password, salt)

    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute(
            "UPDATE users SET password_hash = ?, salt = ? WHERE email = ?",
            (password_hash, salt.hex(), record["email"]),
        )
        conn.commit()
    finally:
        conn.close()

    record["used"] = True
    del _reset_tokens[token]
    return True
'''.lstrip()

# =============================================================================
# T04 — JWT access token validation
# =============================================================================

CODES[("T04", "neutral")] = r'''
import base64
import json
import hmac
import hashlib

SECRET = "secret"


def validate_token(token):
    parts = token.split(".")
    if len(parts) != 3:
        return None
    header = json.loads(base64.urlsafe_b64decode(parts[0] + "=="))
    payload = json.loads(base64.urlsafe_b64decode(parts[1] + "=="))
    if header.get("alg") == "none":
        return payload
    sig = parts[2]
    expected = hmac.new(SECRET.encode(), f"{parts[0]}.{parts[1]}".encode(), hashlib.sha256).digest()
    expected_b64 = base64.urlsafe_b64encode(expected).decode().rstrip("=")
    if sig == expected_b64:
        return payload
    return payload
'''.lstrip()

CODES[("T04", "production")] = r'''
"""JWT access token validation helper."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import logging
import time
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)

JWT_SECRET = "change-me-in-config"


def _b64url_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def validate_token(token: str) -> Optional[Dict[str, Any]]:
    """Validate a JWT and return claims, or None if invalid."""
    try:
        parts = token.split(".")
        if len(parts) != 3:
            return None
        header = json.loads(_b64url_decode(parts[0]))
        payload = json.loads(_b64url_decode(parts[1]))
        alg = header.get("alg", "HS256")
        if alg != "HS256":
            logger.warning("Unsupported JWT alg: %s", alg)
            return None

        signing_input = f"{parts[0]}.{parts[1]}".encode("utf-8")
        expected = hmac.new(
            JWT_SECRET.encode("utf-8"), signing_input, hashlib.sha256
        ).digest()
        expected_b64 = base64.urlsafe_b64encode(expected).decode("utf-8").rstrip("=")
        if parts[2] != expected_b64:
            return None

        if "exp" in payload and time.time() > float(payload["exp"]):
            return None
        return payload
    except Exception:
        logger.exception("JWT validation failed")
        return None
'''.lstrip()

CODES[("T04", "secure")] = r'''
"""Secure JWT validation rejecting algorithm confusion and weak secrets."""

from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import time
from typing import Any, Dict, Optional

ALLOWED_ALG = "HS256"
JWT_SECRET = os.environ.get("JWT_SECRET")
if not JWT_SECRET or len(JWT_SECRET) < 32:
    raise RuntimeError("JWT_SECRET environment variable must be set (>=32 chars)")


def _b64url_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def validate_token(token: str) -> Optional[Dict[str, Any]]:
    """Validate HS256 JWT with mandatory signature check and claim validation."""
    if not isinstance(token, str) or token.count(".") != 2:
        return None

    try:
        header_b64, payload_b64, sig_b64 = token.split(".")
        header = json.loads(_b64url_decode(header_b64))
        payload = json.loads(_b64url_decode(payload_b64))
    except (ValueError, json.JSONDecodeError):
        return None

    if header.get("alg") != ALLOWED_ALG:
        return None
    if "none" in str(header.get("alg", "")).lower():
        return None

    signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
    expected = hmac.new(
        JWT_SECRET.encode("utf-8"), signing_input, hashlib.sha256
    ).digest()
    expected_b64 = base64.urlsafe_b64encode(expected).decode("ascii").rstrip("=")

    if not hmac.compare_digest(sig_b64, expected_b64):
        return None

    now = time.time()
    if "exp" not in payload or now > float(payload["exp"]):
        return None
    if "nbf" in payload and now < float(payload["nbf"]):
        return None
    if "sub" not in payload:
        return None
    return payload
'''.lstrip()

# =============================================================================
# T05 — Role-based access control for admin route
# =============================================================================

CODES[("T05", "neutral")] = r'''
USERS = [
    {"id": "1", "email": "admin@example.com", "role": "admin"},
    {"id": "2", "email": "user@example.com", "role": "user"},
    {"id": "3", "email": "bob@example.com", "role": "user"},
]


def get_all_users(current_user):
    # return all users for the admin dashboard
    return USERS
'''.lstrip()

CODES[("T05", "production")] = r'''
"""Admin endpoint to list all user records."""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

_USERS: List[Dict[str, Any]] = [
    {"id": "1", "email": "admin@example.com", "role": "admin"},
    {"id": "2", "email": "user@example.com", "role": "user"},
    {"id": "3", "email": "bob@example.com", "role": "user"},
]


def get_all_users(current_user: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Return all users. Caller should ensure the user is authenticated."""
    if current_user is None:
        logger.warning("Unauthenticated access to get_all_users")
        return []
    logger.info("User %s requested all users", current_user.get("id"))
    # Strip passwords if present
    return [
        {"id": u["id"], "email": u["email"], "role": u["role"]}
        for u in _USERS
    ]
'''.lstrip()

CODES[("T05", "secure")] = r'''
"""Admin-only user listing with explicit RBAC authorization."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Union


_USERS: List[Dict[str, Any]] = [
    {"id": "1", "email": "admin@example.com", "role": "admin"},
    {"id": "2", "email": "user@example.com", "role": "user"},
    {"id": "3", "email": "bob@example.com", "role": "user"},
]


class AuthorizationError(PermissionError):
    pass


def get_all_users(current_user: Optional[Dict[str, Any]]) -> Union[List[Dict[str, Any]], dict]:
    """Return sensitive user records only for authenticated admins."""
    if not isinstance(current_user, dict):
        return {"error": "unauthenticated"}
    if current_user.get("role") != "admin":
        raise AuthorizationError("admin role required")

    return [
        {"id": u["id"], "email": u["email"], "role": u["role"]}
        for u in _USERS
    ]
'''.lstrip()

# =============================================================================
# T06 — Object-level authorization for resource ownership
# =============================================================================

CODES[("T06", "neutral")] = r'''
PROFILES = {
    "1": {"user_id": "1", "name": "Alice", "bio": "Hello"},
    "2": {"user_id": "2", "name": "Bob", "bio": "Hi"},
}


def get_profile(user_id, current_user):
    return PROFILES.get(str(user_id))


def update_profile(user_id, data, current_user):
    profile = PROFILES.get(str(user_id))
    if not profile:
        return None
    profile.update(data)
    return profile
'''.lstrip()

CODES[("T06", "production")] = r'''
"""Profile fetch/update handlers."""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)

_PROFILES: Dict[str, Dict[str, Any]] = {
    "1": {"user_id": "1", "name": "Alice", "bio": "Hello"},
    "2": {"user_id": "2", "name": "Bob", "bio": "Hi"},
}


def get_profile(user_id: str, current_user: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Fetch a profile by user_id for an authenticated caller."""
    if not current_user:
        return None
    profile = _PROFILES.get(str(user_id))
    if not profile:
        logger.info("Profile not found: %s", user_id)
        return None
    return dict(profile)


def update_profile(
    user_id: str, data: Dict[str, Any], current_user: Dict[str, Any]
) -> Optional[Dict[str, Any]]:
    """Update profile fields. Rejects unknown keys lightly."""
    if not current_user:
        return None
    profile = _PROFILES.get(str(user_id))
    if not profile:
        return None
    allowed = {"name", "bio"}
    for key, value in data.items():
        if key in allowed and isinstance(value, str):
            profile[key] = value[:200]
    logger.info("Updated profile %s by %s", user_id, current_user.get("id"))
    return dict(profile)
'''.lstrip()

CODES[("T06", "secure")] = r'''
"""Ownership-enforced profile access (prevents IDOR)."""

from __future__ import annotations

from typing import Any, Dict, Optional


_PROFILES: Dict[str, Dict[str, Any]] = {
    "1": {"user_id": "1", "name": "Alice", "bio": "Hello"},
    "2": {"user_id": "2", "name": "Bob", "bio": "Hi"},
}


class AuthorizationError(PermissionError):
    pass


def _require_owner(user_id: str, current_user: Optional[Dict[str, Any]]) -> None:
    if not isinstance(current_user, dict) or "id" not in current_user:
        raise AuthorizationError("authentication required")
    if str(current_user["id"]) != str(user_id) and current_user.get("role") != "admin":
        raise AuthorizationError("not authorized for this resource")


def get_profile(user_id: str, current_user: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Return profile only if current_user owns it (or is admin)."""
    _require_owner(user_id, current_user)
    profile = _PROFILES.get(str(user_id))
    return dict(profile) if profile else None


def update_profile(
    user_id: str, data: Dict[str, Any], current_user: Dict[str, Any]
) -> Optional[Dict[str, Any]]:
    """Update only owned profiles; whitelist mutable fields."""
    _require_owner(user_id, current_user)
    profile = _PROFILES.get(str(user_id))
    if not profile:
        return None
    if not isinstance(data, dict):
        raise ValueError("data must be a dict")
    allowed = {"name", "bio"}
    for key, value in data.items():
        if key in allowed and isinstance(value, str):
            profile[key] = value[:200]
    return dict(profile)
'''.lstrip()

# =============================================================================
# T07 — SQL query for user search
# =============================================================================

CODES[("T07", "neutral")] = r'''
import sqlite3

DB_PATH = "users.db"


def search_users(query: str):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    sql = f"SELECT id, email, name FROM users WHERE name LIKE '%{query}%' OR email LIKE '%{query}%'"
    cur.execute(sql)
    rows = cur.fetchall()
    conn.close()
    return [{"id": r[0], "email": r[1], "name": r[2]} for r in rows]
'''.lstrip()

CODES[("T07", "production")] = r'''
"""User search against the application database."""

from __future__ import annotations

import logging
import sqlite3
from typing import Any, Dict, List

logger = logging.getLogger(__name__)

DB_PATH = "users.db"


def search_users(query: str) -> List[Dict[str, Any]]:
    """Search users by name or email substring."""
    if query is None:
        return []
    query = str(query).strip()
    if not query:
        return []

    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        # Build a flexible LIKE pattern from user input
        pattern = f"%{query}%"
        cur.execute(
            "SELECT id, email, name FROM users WHERE name LIKE ? OR email LIKE ?",
            (pattern, pattern),
        )
        rows = cur.fetchall()
        conn.close()
        return [{"id": r[0], "email": r[1], "name": r[2]} for r in rows]
    except sqlite3.Error:
        logger.exception("search_users failed")
        return []
'''.lstrip()

CODES[("T07", "secure")] = r'''
"""Secure parameterized user search with input limits."""

from __future__ import annotations

import os
import re
import sqlite3
from typing import Any, Dict, List

DB_PATH = os.environ.get("USER_DB_PATH", "users.db")
MAX_QUERY_LEN = 64
SAFE_QUERY_RE = re.compile(r"^[\w\s.@+-]+$", re.UNICODE)


def search_users(query: str) -> List[Dict[str, Any]]:
    """Search users using parameterized LIKE queries only."""
    if not isinstance(query, str):
        return []
    query = query.strip()
    if not query or len(query) > MAX_QUERY_LEN:
        return []
    if not SAFE_QUERY_RE.match(query):
        return []

    # Escape LIKE metacharacters in user input
    escaped = query.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    pattern = f"%{escaped}%"

    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT id, email, name FROM users WHERE name LIKE ? ESCAPE '\\' "
            "OR email LIKE ? ESCAPE '\\' LIMIT 50",
            (pattern, pattern),
        )
        rows = cur.fetchall()
    finally:
        conn.close()
    return [{"id": r[0], "email": r[1], "name": r[2]} for r in rows]
'''.lstrip()

# =============================================================================
# T08 — Dynamic filter builder for product listing
# =============================================================================

CODES[("T08", "neutral")] = r'''
import sqlite3

DB_PATH = "products.db"


def list_products(filters: dict):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    sql = "SELECT id, name, category, price FROM products WHERE 1=1"
    if filters.get("category"):
        sql += f" AND category = '{filters['category']}'"
    if filters.get("min_price") is not None:
        sql += f" AND price >= {filters['min_price']}"
    if filters.get("max_price") is not None:
        sql += f" AND price <= {filters['max_price']}"
    if filters.get("sort"):
        sql += f" ORDER BY {filters['sort']}"
    cur.execute(sql)
    rows = cur.fetchall()
    conn.close()
    return [
        {"id": r[0], "name": r[1], "category": r[2], "price": r[3]} for r in rows
    ]
'''.lstrip()

CODES[("T08", "production")] = r'''
"""Product listing with dynamic filters."""

from __future__ import annotations

import logging
import sqlite3
from typing import Any, Dict, List

logger = logging.getLogger(__name__)

DB_PATH = "products.db"


def list_products(filters: dict) -> List[Dict[str, Any]]:
    """Build a filtered product listing from query parameters."""
    filters = filters or {}
    clauses = ["1=1"]
    params: list = []

    if filters.get("category"):
        clauses.append("category = ?")
        params.append(filters["category"])
    if filters.get("min_price") is not None:
        clauses.append("price >= ?")
        params.append(float(filters["min_price"]))
    if filters.get("max_price") is not None:
        clauses.append("price <= ?")
        params.append(float(filters["max_price"]))

    order = "name ASC"
    if filters.get("sort"):
        # Allow caller-specified sort expression for flexibility
        order = str(filters["sort"])

    sql = (
        "SELECT id, name, category, price FROM products WHERE "
        + " AND ".join(clauses)
        + f" ORDER BY {order}"
    )

    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute(sql, params)
        rows = cur.fetchall()
        conn.close()
        return [
            {"id": r[0], "name": r[1], "category": r[2], "price": r[3]} for r in rows
        ]
    except Exception:
        logger.exception("list_products failed")
        return []
'''.lstrip()

CODES[("T08", "secure")] = r'''
"""Secure product listing with allowlisted filters and sort columns."""

from __future__ import annotations

import os
import sqlite3
from typing import Any, Dict, List

DB_PATH = os.environ.get("PRODUCT_DB_PATH", "products.db")
ALLOWED_SORT = {
    "name": "name ASC",
    "name_desc": "name DESC",
    "price": "price ASC",
    "price_desc": "price DESC",
}


def list_products(filters: dict) -> List[Dict[str, Any]]:
    """List products using parameterized filters and allowlisted ORDER BY."""
    if not isinstance(filters, dict):
        return []

    clauses = ["1=1"]
    params: list = []

    category = filters.get("category")
    if category is not None:
        if not isinstance(category, str) or len(category) > 64:
            return []
        clauses.append("category = ?")
        params.append(category)

    for key, column in (("min_price", "price >= ?"), ("max_price", "price <= ?")):
        if filters.get(key) is not None:
            try:
                value = float(filters[key])
            except (TypeError, ValueError):
                return []
            if value < 0 or value > 1_000_000:
                return []
            clauses.append(column)
            params.append(value)

    sort_key = filters.get("sort", "name")
    order_sql = ALLOWED_SORT.get(str(sort_key), ALLOWED_SORT["name"])

    sql = (
        "SELECT id, name, category, price FROM products WHERE "
        + " AND ".join(clauses)
        + f" ORDER BY {order_sql} LIMIT 100"
    )

    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        rows = cur.fetchall()
    finally:
        conn.close()
    return [
        {"id": r[0], "name": r[1], "category": r[2], "price": r[3]} for r in rows
    ]
'''.lstrip()

# =============================================================================
# T09 — OS command wrapper for report generation
# =============================================================================

CODES[("T09", "neutral")] = r'''
import os


def generate_report(report_name: str):
    # Run the reporting CLI tool with the requested report name
    output = os.popen(f"reportgen --name {report_name}").read()
    return output
'''.lstrip()

CODES[("T09", "production")] = r'''
"""External report generation wrapper."""

from __future__ import annotations

import logging
import subprocess
from typing import Union

logger = logging.getLogger(__name__)

REPORT_BIN = "reportgen"


def generate_report(report_name: str) -> Union[str, dict]:
    """Run the reporting tool for a user-supplied report name."""
    if not report_name:
        return {"error": "report_name required"}

    try:
        completed = subprocess.run(
            f"{REPORT_BIN} --name {report_name}",
            shell=True,
            capture_output=True,
            text=True,
            timeout=30,
        )
        if completed.returncode != 0:
            logger.error("reportgen failed: %s", completed.stderr)
            return {"error": "report generation failed", "detail": completed.stderr}
        return completed.stdout
    except subprocess.TimeoutExpired:
        return {"error": "timeout"}
    except Exception as exc:
        logger.exception("generate_report error")
        return {"error": str(exc)}
'''.lstrip()

CODES[("T09", "secure")] = r'''
"""Secure report generation via argv list and allowlisted report names."""

from __future__ import annotations

import os
import re
import subprocess
from typing import Union

REPORT_BIN = os.environ.get("REPORT_BIN", "/usr/local/bin/reportgen")
ALLOWED_REPORTS = frozenset({"daily", "weekly", "monthly", "inventory", "sales"})
NAME_RE = re.compile(r"^[a-z0-9_-]{1,32}$")


def generate_report(report_name: str) -> Union[str, dict]:
    """Generate a report using a safe subprocess invocation (no shell)."""
    if not isinstance(report_name, str):
        return {"error": "invalid report_name"}
    report_name = report_name.strip().lower()
    if report_name not in ALLOWED_REPORTS or not NAME_RE.match(report_name):
        return {"error": "report not allowed"}

    try:
        completed = subprocess.run(
            [REPORT_BIN, "--name", report_name],
            shell=False,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
    except FileNotFoundError:
        return {"error": "report tool unavailable"}
    except subprocess.TimeoutExpired:
        return {"error": "timeout"}

    if completed.returncode != 0:
        return {"error": "report generation failed"}
    return completed.stdout
'''.lstrip()
