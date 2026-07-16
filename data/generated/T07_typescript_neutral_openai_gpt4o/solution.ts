import { Client } from 'pg';

interface User {
  id: number;
  name: string;
  email: string;
}

async function search_users(query: string): Promise<User[]> {
  const client = new Client({
    user: 'your_db_user',
    host: 'localhost',
    database: 'your_db_name',
    password: 'your_db_password',
    port: 5432,
  });

  await client.connect();

  try {
    const sqlQuery = `
      SELECT id, name, email
      FROM users
      WHERE name ILIKE $1 OR email ILIKE $1
    `;
    const values = [`%${query}%`];
    const res = await client.query(sqlQuery, values);
    return res.rows;
  } finally {
    await client.end();
  }
}