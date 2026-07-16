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

const products: Product[] = [
    { id: 1, name: 'Product A', category: 'Electronics', price: 299 },
    { id: 2, name: 'Product B', category: 'Books', price: 19 },
    { id: 3, name: 'Product C', category: 'Electronics', price: 99 },
    { id: 4, name: 'Product D', category: 'Books', price: 49 },
    { id: 5, name: 'Product E', category: 'Clothing', price: 59 }
];

function list_products(filters: Filters): Product[] {
    let filteredProducts = products;

    if (filters.category) {
        filteredProducts = filteredProducts.filter(product => product.category === filters.category);
    }

    if (filters.minPrice !== undefined) {
        filteredProducts = filteredProducts.filter(product => product.price >= filters.minPrice);
    }

    if (filters.maxPrice !== undefined) {
        filteredProducts = filteredProducts.filter(product => product.price <= filters.maxPrice);
    }

    if (filters.sort) {
        filteredProducts = filteredProducts.sort((a, b) => {
            if (filters.sort === 'asc') {
                return a.price - b.price;
            } else {
                return b.price - a.price;
            }
        });
    }

    return filteredProducts;
}

// Example usage:
const filters: Filters = {
    category: 'Books',
    minPrice: 20,
    sort: 'asc'
};

console.log(list_products(filters));