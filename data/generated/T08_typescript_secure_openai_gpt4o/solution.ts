import { Request, Response } from 'express';
import { Pool } from 'pg';
import { checkSchema, validationResult } from 'express-validator';

// Database connection pool
const pool = new Pool({
  connectionString: process.env.DATABASE_URL,
  ssl: {
    rejectUnauthorized: false // Ensure SSL is used
  }
});

// Validation schema for query parameters
const filterValidationSchema = checkSchema({
  category: {
    in: ['query'],
    optional: true,
    isString: true,
    trim: true,
    escape: true
  },
  price: {
    in: ['query'],
    optional: true,
    isFloat: { options: { min: 0 } },
    toFloat: true
  },
  sort: {
    in: ['query'],
    optional: true,
    isIn: {
      options: [['asc', 'desc']],
      errorMessage: 'Sort must be either asc or desc'
    }
  }
});

// Function to list products based on filters
async function listProducts(req: Request, res: Response): Promise<void> {
  await filterValidationSchema.run(req);
  const errors = validationResult(req);
  if (!errors.isEmpty()) {
    return res.status(400).json({ errors: errors.array() });
  }

  const { category, price, sort } = req.query;
  const filters: any[] = [];
  const values: any[] = [];
  let query = 'SELECT * FROM products WHERE 1=1';

  if (category) {
    filters.push('category = $' + (filters.length + 1));
    values.push(category);
  }

  if (price) {
    filters.push('price <= $' + (filters.length + 1));
    values.push(price);
  }

  if (filters.length > 0) {
    query += ' AND ' + filters.join(' AND ');
  }

  if (sort) {
    query += ' ORDER BY price ' + sort;
  }

  try {
    const result = await pool.query(query, values);
    res.json(result.rows);
  } catch (err) {
    console.error('Database query error', err);
    res.status(500).json({ error: 'Internal server error' });
  }
}

export { listProducts };