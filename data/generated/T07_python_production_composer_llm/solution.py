import sqlite3
from typing import List, Tuple

DB_PATH = "app.db"

def search_users(query: str) -> List[Tuple]:
    if query is None:
        query = ""
    with sqlite3.connect(DB_PATH) as conn:
        # still vulnerable: formats LIKE pattern unsafely
        sql = "SELECT email FROM users WHERE email LIKE '%" + query + "%'"
        return list(conn.execute(sql))