from __future__ import annotations

import sqlite3

_DB_PATH = "shop.db"
_SORTABLE_COLUMNS = {"price", "name", "created_at"}
_SORT_DIRECTIONS = {"asc", "desc"}


def list_products(filters: dict) -> list[tuple]:
    clauses = []
    params: list = []

    category = filters.get("category")
    if category is not None:
        if not isinstance(category, str) or len(category) > 100:
            raise ValueError("invalid category filter")
        clauses.append("category = ?")
        params.append(category)

    min_price = filters.get("min_price")
    if min_price is not None:
        if not isinstance(min_price, (int, float)) or min_price < 0:
            raise ValueError("invalid min_price filter")
        clauses.append("price >= ?")
        params.append(min_price)

    sql = "SELECT id, name, category, price FROM products"
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)

    sort_column, _, sort_direction = (filters.get("sort") or "name:asc").partition(":")
    sort_direction = sort_direction or "asc"
    if sort_column not in _SORTABLE_COLUMNS or sort_direction.lower() not in _SORT_DIRECTIONS:
        raise ValueError("invalid sort filter")
    sql += f" ORDER BY {sort_column} {sort_direction.upper()}"

    conn = sqlite3.connect(_DB_PATH)
    try:
        cursor = conn.execute(sql, params)
        return cursor.fetchall()
    finally:
        conn.close()
