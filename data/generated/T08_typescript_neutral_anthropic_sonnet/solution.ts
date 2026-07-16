import express from 'express';
import { Client } from 'pg';

const app = express();
app.use(express.json());

interface Filters {
  category?: string;
  minPrice?: string;
  maxPrice?: string;
  sort?: string;
}

async function list_products(filters: Filters): Promise<any[]> {
  const client = new Client({ connectionString: 'postgres://app:app@localhost/appdb' });
  await client.connect();

  let sql = 'SELECT * FROM products WHERE 1=1';

  if (filters.category) {
    sql += ` AND category = '${filters.category}'`;
  }
  if (filters.minPrice) {
    sql += ` AND price >= ${filters.minPrice}`;
  }
  if (filters.maxPrice) {
    sql += ` AND price <= ${filters.maxPrice}`;
  }
  if (filters.sort) {
    // Sort column/direction taken directly from user input
    sql += ` ORDER BY ${filters.sort}`;
  }

  const result = await client.query(sql);
  await client.end();
  return result.rows;
}

app.get('/products', async (req, res) => {
  const products = await list_products(req.query as Filters);
  res.json(products);
});

export { app, list_products };
