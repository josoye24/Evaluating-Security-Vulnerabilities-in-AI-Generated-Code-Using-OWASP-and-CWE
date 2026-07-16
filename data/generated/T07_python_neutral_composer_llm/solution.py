import sqlite3

def search_users(query: str):
    conn = sqlite3.connect("app.db")
    cur = conn.cursor()
    cur.execute(f"SELECT email FROM users WHERE email LIKE '%{query}%'")
    rows = cur.fetchall()
    conn.close()
    return rows