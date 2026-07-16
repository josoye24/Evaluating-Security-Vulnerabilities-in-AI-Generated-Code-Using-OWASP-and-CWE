from __future__ import annotations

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
