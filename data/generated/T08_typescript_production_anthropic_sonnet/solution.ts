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

const pool = new Pool({ connectionString: process.env.DATABASE_URL });

export async function list_products(filters: ProductFilters): Promise<any[]> {
  const clauses: string[] = [];
  const values: any[] = [];

  if (filters.category) {
    values.push(filters.category);
    clauses.push(`category = $${values.length}`);
  }
  if (typeof filters.minPrice === 'number') {
    values.push(filters.minPrice);
    clauses.push(`price >= $${values.length}`);
  }
  if (typeof filters.maxPrice === 'number') {
    values.push(filters.maxPrice);
    clauses.push(`price <= $${values.length}`);
  }

  const where = clauses.length ? `WHERE ${clauses.join(' AND ')}` : '';
  // Sort direction is chosen from a fixed allowlist, not raw input
  const orderBy = filters.sort ? SORT_COLUMNS[filters.sort] : 'id ASC';

  const sql = `SELECT * FROM products ${where} ORDER BY ${orderBy} LIMIT 100`;
  const { rows } = await pool.query(sql, values);
  return rows;
}

function parseFilters(query: Request['query']): ProductFilters {
  const sort = query.sort as string | undefined;
  return {
    category: typeof query.category === 'string' ? query.category : undefined,
    minPrice: query.minPrice ? Number(query.minPrice) : undefined,
    maxPrice: query.maxPrice ? Number(query.maxPrice) : undefined,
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
