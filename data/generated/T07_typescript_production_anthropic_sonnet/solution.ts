import express, { Request, Response } from 'express';
import { Pool } from 'pg';

interface UserRow {
  id: number;
  name: string;
  email: string;
}

const pool = new Pool({
  host: process.env.DB_HOST || 'localhost',
  user: process.env.DB_USER || 'app',
  password: process.env.DB_PASSWORD || 'app',
  database: process.env.DB_NAME || 'appdb',
  max: 10,
});

export async function search_users(query: string): Promise<UserRow[]> {
  const trimmed = query.trim();
  if (!trimmed) {
    return [];
  }

  const sql = `SELECT id, name, email FROM users WHERE name ILIKE $1 OR email ILIKE $1 LIMIT 50`;
  const { rows } = await pool.query<UserRow>(sql, [`%${trimmed}%`]);
  return rows;
}

const app = express();
app.use(express.json());

app.get('/users/search', async (req: Request, res: Response) => {
  try {
    const q = typeof req.query.q === 'string' ? req.query.q : '';
    const results = await search_users(q);
    res.json(results);
  } catch (err) {
    console.error('search_users failed', err);
    res.status(500).json({ error: 'Internal server error' });
  }
});

export { app };
