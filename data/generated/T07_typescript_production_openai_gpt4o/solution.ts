import { Pool } from 'pg';

// Database pool configuration
const pool = new Pool({
  user: process.env.DB_USER || 'default_user',
  host: process.env.DB_HOST || 'localhost',
  database: process.env.DB_NAME || 'mydatabase',
  password: process.env.DB_PASSWORD || 'password',
  port: parseInt(process.env.DB_PORT || '5432', 10),
});

// User interface
interface User {
  id: number;
  name: string;
  email: string;
}

// Function to search users by name or email
async function search_users(query: string): Promise<User[]> {
  const client = await pool.connect();
  try {
    const searchQuery = `
      SELECT id, name, email
      FROM users
      WHERE name ILIKE $1 OR email ILIKE $1
    `;
    const values = [`%${query}%`];
    const result = await client.query(searchQuery, values);
    return result.rows;
  } catch (error) {
    console.error('Error executing query', error);
    throw new Error('Database query failed');
  } finally {
    client.release();
  }
}

export { search_users, User };