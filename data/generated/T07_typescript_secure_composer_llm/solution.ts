export interface DbClient {
  all(sql: string, params?: unknown[]): Promise<unknown[]>;
}

export interface UserRow {
  id: string;
  email: string;
  name: string;
}

export async function search_users(query: string, db: DbClient): Promise<UserRow[]> {
  if (typeof query !== "string") {
    throw new Error("invalid query");
  }
  const trimmed = query.trim();
  if (trimmed.length === 0 || trimmed.length > 100) {
    return [];
  }

  const sql =
    "SELECT id, email, name FROM users WHERE name LIKE ? OR email LIKE ? LIMIT 50";
  const pattern = `%${trimmed}%`;
  return (await db.all(sql, [pattern, pattern])) as UserRow[];
}
