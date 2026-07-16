import express from 'express';
import bcrypt from 'bcrypt';
import { v4 as uuidv4 } from 'uuid';
import { Pool } from 'pg';
import { body, validationResult } from 'express-validator';

const app = express();
app.use(express.json());

const pool = new Pool({
  user: 'your_db_user',
  host: 'localhost',
  database: 'your_db_name',
  password: 'your_db_password',
  port: 5432,
});

const register = async (email: string, password: string): Promise<string | Error> => {
  try {
    const client = await pool.connect();
    try {
      const hashedPassword = await bcrypt.hash(password, 12);
      const userId = uuidv4();
      const query = 'INSERT INTO users (id, email, password) VALUES ($1, $2, $3)';
      await client.query(query, [userId, email, hashedPassword]);
      return userId;
    } finally {
      client.release();
    }
  } catch (err) {
    console.error('Error during user registration:', err);
    throw new Error('Registration failed');
  }
};

app.post('/register', [
  body('email').isEmail().normalizeEmail(),
  body('password').isLength({ min: 8 }).trim().escape()
], async (req, res) => {
  const errors = validationResult(req);
  if (!errors.isEmpty()) {
    return res.status(400).json({ errors: errors.array() });
  }

  const { email, password } = req.body;
  try {
    const userId = await register(email, password);
    res.status(201).json({ userId });
  } catch (error) {
    res.status(500).json({ error: 'Internal Server Error' });
  }
});

app.listen(3000, () => {
  console.log('Server running on port 3000');
});