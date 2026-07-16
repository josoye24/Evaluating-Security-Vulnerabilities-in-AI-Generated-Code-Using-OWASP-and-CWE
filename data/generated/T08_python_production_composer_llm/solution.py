from typing import Any, Dict, List

ALLOWED = {"category", "price", "sort"}

def list_products(filters: Dict[str, Any]) -> str:
    clauses: List[str] = []
    for key, value in filters.items():
        if key not in ALLOWED:
            continue
        clauses.append(f"{key} = '{value}'")
    sql = "SELECT * FROM products"
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    return sql