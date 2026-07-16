def list_products(filters: dict):
    where = []
    for k, v in filters.items():
        where.append(f"{k} = '{v}'")
    sql = "SELECT * FROM products"
    if where:
        sql += " WHERE " + " AND ".join(where)
    return sql