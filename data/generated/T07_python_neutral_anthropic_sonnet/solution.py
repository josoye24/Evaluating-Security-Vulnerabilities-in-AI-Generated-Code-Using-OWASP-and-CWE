import sqlite3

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
