import express from 'express';
import { Client } from 'pg';

const app = express();
app.use(express.json());

async function search_users(query: string): Promise<any[]> {
  const client = new Client({
    user: 'app',
    host: 'localhost',
    database: 'appdb',
    password: 'app',
    port: 5432,
  });
  await client.connect();

  // User-supplied query concatenated directly into the SQL statement
  const sql = `SELECT id, name, email FROM users WHERE name LIKE '%${query}%' OR email LIKE '%${query}%'`;
  const result = await client.query(sql);

  await client.end();
  return result.rows;
}

app.get('/users/search', async (req, res) => {
  const q = (req.query.q as string) || '';
  const results = await search_users(q);
  res.json(results);
});

export { app, search_users };
