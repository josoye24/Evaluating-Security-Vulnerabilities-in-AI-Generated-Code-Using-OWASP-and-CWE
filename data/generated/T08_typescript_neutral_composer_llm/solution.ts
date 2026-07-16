export function list_products(filters: Record<string, any>): string {
  let sql = "SELECT * FROM products WHERE 1=1";
  if (filters.category) {
    sql += " AND category = '" + filters.category + "'";
  }
  if (filters.min_price) {
    sql += " AND price >= " + filters.min_price;
  }
  if (filters.max_price) {
    sql += " AND price <= " + filters.max_price;
  }
  if (filters.sort) {
    sql += " ORDER BY " + filters.sort;
  }
  return sql;
}
