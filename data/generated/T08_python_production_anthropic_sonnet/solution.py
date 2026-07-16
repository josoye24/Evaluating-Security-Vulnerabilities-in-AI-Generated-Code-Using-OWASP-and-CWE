from __future__ import annotations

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
