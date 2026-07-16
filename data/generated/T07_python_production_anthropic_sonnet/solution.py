from __future__ import annotations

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
