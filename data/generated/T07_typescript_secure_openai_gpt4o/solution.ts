import { Pool } from 'pg';
import { Request, Response } from 'express';

// Initialize database connection pool
const pool = new Pool({
  user: process.env.DB_USER,
  host: process.env.DB_HOST,
  database: process.env.DB_NAME,
  password: process.env.DB_PASSWORD,
  port: Number(process.env.DB_PORT),
  ssl: {
    rejectUnauthorized: true, // Ensure SSL is used
  },
});

// Function to search users by name or email
async function search_users(query: string): Promise<any[]> {
  // Validate input
  if (typeof query !== 'string' || query.trim() === '') {
    throw new Error('Invalid search query');
  }

  // Sanitize input
  const sanitizedQuery = query.replace(/[^a-zA-Z0-9@. ]/g, '').trim();

  // Use parameterized query to prevent SQL injection
  const sql = `
    SELECT id, name, email 
    FROM users 
    WHERE name ILIKE $1 OR email ILIKE $1
  `;
  const values = [`%${sanitizedQuery}%`];

  try {
    const client = await pool.connect();
    try {
      const result = await client.query(sql, values);
      return result.rows;
    } finally {
      client.release();
    }
  } catch (err) {
    // Log error without exposing sensitive details
    console.error('Database query error', err);
    throw new Error('Internal server error');
  }
}

// Express route handler example
async function handleSearchUsers(req: Request, res: Response) {
  const userQuery = req.query.q as string;

  try {
    // Authorization check (example, implement according to your auth logic)
    if (!req.isAuthenticated || !req.user) {
      return res.status(403).json({ error: 'Unauthorized access' });
    }

    const users = await search_users(userQuery);
    res.json(users);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
}

export { search_users, handleSearchUsers };