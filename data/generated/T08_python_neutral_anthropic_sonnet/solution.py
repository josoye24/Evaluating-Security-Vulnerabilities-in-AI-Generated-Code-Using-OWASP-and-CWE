import sqlite3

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
