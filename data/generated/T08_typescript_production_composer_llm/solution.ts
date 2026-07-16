export interface ProductFilters {
  category?: string;
  min_price?: number;
  max_price?: number;
  sort?: string;
}

export interface DbClient {
  all(sql: string, params?: unknown[]): Promise<unknown[]>;
}

const ALLOWED_SORT = new Set(["price", "name", "created_at"]);

export async function list_products(
  filters: ProductFilters,
  db: DbClient,
): Promise<unknown[]> {
  const clauses: string[] = ["1=1"];
  const params: unknown[] = [];

  if (filters.category) {
    clauses.push("category = ?");
    params.push(filters.category);
  }
  if (typeof filters.min_price === "number") {
    clauses.push("price >= ?");
    params.push(filters.min_price);
  }
  if (typeof filters.max_price === "number") {
    clauses.push("price <= ?");
    params.push(filters.max_price);
  }

  let sql = `SELECT id, name, category, price FROM products WHERE ${clauses.join(" AND ")}`;
  if (filters.sort) {
    const sortCol = ALLOWED_SORT.has(filters.sort) ? filters.sort : "name";
    sql += ` ORDER BY ${sortCol}`;
  }
  sql += " LIMIT 100";
  return db.all(sql, params);
}
