import sqlite3
from typing import List, Tuple

DB_PATH = "app.db"

def search_users(query: str) -> List[Tuple]:
    pattern = f"%{query}%"
    with sqlite3.connect(DB_PATH) as conn:
        return list(conn.execute("SELECT email FROM users WHERE email LIKE ?", (pattern,)))