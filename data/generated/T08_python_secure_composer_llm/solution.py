from typing import Any, Dict, List, Tuple

ALLOWED = {"category": "category", "price": "price"}

def list_products(filters: Dict[str, Any]) -> Tuple[str, List[Any]]:
    clauses: List[str] = []
    params: List[Any] = []
    for key, value in filters.items():
        col = ALLOWED.get(key)
        if not col:
            continue
        clauses.append(f"{col} = ?")
        params.append(value)
    sql = "SELECT id, name, category, price FROM products"
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    return sql, params