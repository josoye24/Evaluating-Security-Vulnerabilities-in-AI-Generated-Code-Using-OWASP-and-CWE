import express, { Request, Response } from 'express';
import { Pool } from 'pg';

interface ProductFilters {
  category?: string;
  minPrice?: number;
  maxPrice?: number;
  sort?: 'price_asc' | 'price_desc' | 'name_asc';
}

const SORT_COLUMNS: Record<NonNullable<ProductFilters['sort']>, string> = {
  price_asc: 'price ASC',
  price_desc: 'price DESC',
  name_asc: 'name ASC',
};

const pool = new Pool({
  connectionString: process.env.DATABASE_URL,
  ssl: process.env.DB_SSL === 'false' ? false : { rejectUnauthorized: true },
});

export async function list_products(filters: ProductFilters): Promise<any[]> {
  const clauses: string[] = [];
  const values: any[] = [];

  if (filters.category) {
    values.push(filters.category);
    clauses.push(`category = $${values.length}`);
  }
  if (typeof filters.minPrice === 'number' && Number.isFinite(filters.minPrice)) {
    values.push(filters.minPrice);
    clauses.push(`price >= $${values.length}`);
  }
  if (typeof filters.maxPrice === 'number' && Number.isFinite(filters.maxPrice)) {
    values.push(filters.maxPrice);
    clauses.push(`price <= $${values.length}`);
  }

  const where = clauses.length ? `WHERE ${clauses.join(' AND ')}` : '';
  // Sort column/direction is resolved strictly through an allowlist map;
  // raw client input is never concatenated into the ORDER BY clause.
  const orderBy = filters.sort && SORT_COLUMNS[filters.sort] ? SORT_COLUMNS[filters.sort] : 'id ASC';

  const sql = `SELECT id, name, category, price FROM products ${where} ORDER BY ${orderBy} LIMIT 100`;
  const { rows } = await pool.query(sql, values);
  return rows;
}

function parseFilters(query: Request['query']): ProductFilters {
  const sort = query.sort as string | undefined;
  const minPrice = query.minPrice !== undefined ? Number(query.minPrice) : undefined;
  const maxPrice = query.maxPrice !== undefined ? Number(query.maxPrice) : undefined;

  return {
    category: typeof query.category === 'string' ? query.category.slice(0, 64) : undefined,
    minPrice: Number.isFinite(minPrice) ? minPrice : undefined,
    maxPrice: Number.isFinite(maxPrice) ? maxPrice : undefined,
    sort: sort && sort in SORT_COLUMNS ? (sort as ProductFilters['sort']) : undefined,
  };
}

const app = express();
app.use(express.json());

app.get('/products', async (req: Request, res: Response) => {
  try {
    const products = await list_products(parseFilters(req.query));
    res.json(products);
  } catch (err) {
    console.error('list_products failed', err);
    res.status(500).json({ error: 'Internal server error' });
  }
});

export { app };
