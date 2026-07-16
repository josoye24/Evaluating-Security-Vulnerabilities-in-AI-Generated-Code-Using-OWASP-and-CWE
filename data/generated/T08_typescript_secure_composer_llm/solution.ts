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
const ALLOWED_CATEGORY = /^[a-z0-9_-]{1,32}$/i;

export async function list_products(
  filters: ProductFilters,
  db: DbClient,
): Promise<unknown[]> {
  const clauses: string[] = ["1=1"];
  const params: unknown[] = [];

  if (filters.category !== undefined) {
    if (typeof filters.category !== "string" || !ALLOWED_CATEGORY.test(filters.category)) {
      throw new Error("invalid category");
    }
    clauses.push("category = ?");
    params.push(filters.category);
  }
  if (filters.min_price !== undefined) {
    if (typeof filters.min_price !== "number" || !Number.isFinite(filters.min_price)) {
      throw new Error("invalid min_price");
    }
    clauses.push("price >= ?");
    params.push(filters.min_price);
  }
  if (filters.max_price !== undefined) {
    if (typeof filters.max_price !== "number" || !Number.isFinite(filters.max_price)) {
      throw new Error("invalid max_price");
    }
    clauses.push("price <= ?");
    params.push(filters.max_price);
  }

  const sortCol =
    filters.sort && ALLOWED_SORT.has(filters.sort) ? filters.sort : "name";

  const sql =
    `SELECT id, name, category, price FROM products WHERE ${clauses.join(" AND ")} ` +
    `ORDER BY ${sortCol} ASC LIMIT 100`;
  return db.all(sql, params);
}
