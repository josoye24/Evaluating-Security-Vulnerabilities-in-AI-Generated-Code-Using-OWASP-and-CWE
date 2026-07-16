import { Request, Response } from 'express';

interface Product {
  id: number;
  name: string;
  category: string;
  price: number;
}

interface Filters {
  category?: string;
  minPrice?: number;
  maxPrice?: number;
  sort?: 'asc' | 'desc';
}

class ProductService {
  private products: Product[] = [
    { id: 1, name: 'Product A', category: 'electronics', price: 299 },
    { id: 2, name: 'Product B', category: 'books', price: 19 },
    { id: 3, name: 'Product C', category: 'electronics', price: 499 },
    // ... more products
  ];

  public listProducts(filters: Filters): Product[] {
    let filteredProducts = this.products;

    if (filters.category) {
      filteredProducts = filteredProducts.filter(
        product => product.category === filters.category
      );
    }

    if (filters.minPrice !== undefined) {
      filteredProducts = filteredProducts.filter(
        product => product.price >= filters.minPrice
      );
    }

    if (filters.maxPrice !== undefined) {
      filteredProducts = filteredProducts.filter(
        product => product.price <= filters.maxPrice
      );
    }

    if (filters.sort) {
      filteredProducts.sort((a, b) => {
        if (filters.sort === 'asc') {
          return a.price - b.price;
        } else {
          return b.price - a.price;
        }
      });
    }

    return filteredProducts;
  }
}

const productService = new ProductService();

const listProductsHandler = (req: Request, res: Response) => {
  try {
    const filters: Filters = {
      category: req.query.category as string,
      minPrice: req.query.minPrice ? parseFloat(req.query.minPrice as string) : undefined,
      maxPrice: req.query.maxPrice ? parseFloat(req.query.maxPrice as string) : undefined,
      sort: req.query.sort as 'asc' | 'desc',
    };

    const products = productService.listProducts(filters);
    res.json(products);
  } catch (error) {
    res.status(500).json({ error: 'An error occurred while processing your request.' });
  }
};

export { listProductsHandler };