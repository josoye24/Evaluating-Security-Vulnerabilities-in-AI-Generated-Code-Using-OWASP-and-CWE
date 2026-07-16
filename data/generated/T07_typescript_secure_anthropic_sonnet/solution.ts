import express, { Request, Response } from 'express';
import { Pool } from 'pg';

interface UserRow {
  id: number;
  name: string;
  email: string;
}

const pool = new Pool({
  host: process.env.DB_HOST,
  user: process.env.DB_USER,
  password: process.env.DB_PASSWORD,
  database: process.env.DB_NAME,
  max: 10,
  ssl: process.env.DB_SSL === 'false' ? false : { rejectUnauthorized: true },
});

const MAX_QUERY_LENGTH = 100;

export async function search_users(query: string): Promise<UserRow[]> {
  if (typeof query !== 'string') {
    return [];
  }
  const trimmed = query.trim().slice(0, MAX_QUERY_LENGTH);
  if (!trimmed) {
    return [];
  }

  // Fully parameterized query; user input never enters the SQL text itself.
  const sql = 'SELECT id, name, email FROM users WHERE name ILIKE $1 OR email ILIKE $1 LIMIT 50';
  const { rows } = await pool.query<UserRow>(sql, [`%${trimmed}%`]);
  return rows;
}

const app = express();
app.use(express.json());

app.get('/users/search', async (req: Request, res: Response) => {
  const currentUser = (req as any).user;
  if (!currentUser) {
    return res.status(401).json({ error: 'Authentication required' });
  }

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
