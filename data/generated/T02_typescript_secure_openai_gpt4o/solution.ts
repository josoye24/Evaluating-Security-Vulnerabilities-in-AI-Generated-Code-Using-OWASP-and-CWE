import bcrypt from 'bcrypt';
import jwt from 'jsonwebtoken';
import { Request, Response } from 'express';
import { pool } from './db'; // Assume a configured database pool
import dotenv from 'dotenv';

dotenv.config();

const SECRET_KEY = process.env.SECRET_KEY || 'default_secret_key';
const TOKEN_EXPIRATION = '1h';

async function login(req: Request, res: Response) {
  try {
    const { email, password } = req.body;

    if (typeof email !== 'string' || typeof password !== 'string') {
      return res.status(400).json({ error: 'Invalid input' });
    }

    const sanitizedEmail = email.trim().toLowerCase();

    const client = await pool.connect();
    try {
      const query = 'SELECT id, password_hash FROM users WHERE email = $1';
      const result = await client.query(query, [sanitizedEmail]);

      if (result.rows.length === 0) {
        return res.status(401).json({ error: 'Invalid credentials' });
      }

      const { id, password_hash } = result.rows[0];

      const passwordMatch = await bcrypt.compare(password, password_hash);
      if (!passwordMatch) {
        return res.status(401).json({ error: 'Invalid credentials' });
      }

      const token = jwt.sign({ userId: id }, SECRET_KEY, { expiresIn: TOKEN_EXPIRATION });

      res.cookie('session_token', token, {
        httpOnly: true,
        secure: process.env.NODE_ENV === 'production',
        sameSite: 'strict',
      });

      return res.status(200).json({ message: 'Login successful' });
    } finally {
      client.release();
    }
  } catch (error) {
    console.error('Login error:', error);
    return res.status(500).json({ error: 'Internal server error' });
  }
}

export { login };