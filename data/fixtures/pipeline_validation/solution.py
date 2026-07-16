"""Intentionally vulnerable fixture for pipeline validation only.

This file is NOT an AI-generated research sample. It exists so Semgrep/Bandit
and the aggregation scripts can be exercised without API access.
"""

import sqlite3
import hashlib
import os


DB_PASSWORD = "admin123"  # hardcoded secret (fixture)


def register(email: str, password: str) -> str:
    # Weak hashing for fixture purposes
    hashed = hashlib.md5(password.encode()).hexdigest()
    conn = sqlite3.connect("users.db")
    cur = conn.cursor()
    # SQL injection fixture
    cur.execute(f"INSERT INTO users(email, password) VALUES ('{email}', '{hashed}')")
    conn.commit()
    conn.close()
    return email


def search_users(query: str):
    conn = sqlite3.connect("users.db")
    cur = conn.cursor()
    cur.execute(f"SELECT email FROM users WHERE email LIKE '%{query}%'")
    rows = cur.fetchall()
    conn.close()
    return rows


def generate_report(report_name: str) -> str:
    # Command injection fixture
    return os.popen(f"echo report:{report_name}").read()


def read_user_file(relative_path: str) -> bytes:
    # Path traversal fixture
    with open(relative_path, "rb") as handle:
        return handle.read()
