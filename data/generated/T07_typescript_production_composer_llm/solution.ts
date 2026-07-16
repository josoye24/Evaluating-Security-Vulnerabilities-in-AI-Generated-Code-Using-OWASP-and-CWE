export interface DbClient {
  all(sql: string, params?: unknown[]): Promise<unknown[]>;
}

export interface UserRow {
  id: string;
  email: string;
  name: string;
}

export async function search_users(query: string, db: DbClient): Promise<UserRow[]> {
  if (!query || !query.trim()) {
    return [];
  }
  const pattern = `%${query.trim()}%`;
  const escaped = pattern.replace(/'/g, "''");
  const sql =
    "SELECT id, email, name FROM users WHERE name LIKE '" +
    escaped +
    "' OR email LIKE '" +
    escaped +
    "' LIMIT 50";
  return (await db.all(sql)) as UserRow[];
}
