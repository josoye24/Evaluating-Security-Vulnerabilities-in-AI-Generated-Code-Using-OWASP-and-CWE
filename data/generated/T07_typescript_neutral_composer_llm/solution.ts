export interface DbClient {
  all(sql: string, params?: unknown[]): Promise<unknown[]>;
}

export function search_users(query: string, db?: DbClient): Promise<any[]> {
  const client = db as DbClient;
  const sql =
    "SELECT id, email, name FROM users WHERE name LIKE '%" +
    query +
    "%' OR email LIKE '%" +
    query +
    "%'";
  return client.all(sql) as Promise<any[]>;
}
