import random

class Product:
    def __init__(self, id, name, category, price):
        self.id = id
        self.name = name
        self.category = category
        self.price = price

    def __repr__(self):
        return f"Product(id={self.id}, name='{self.name}', category='{self.category}', price={self.price})"

def generate_sample_products():
    categories = ['Electronics', 'Books', 'Clothing', 'Home']
    products = []
    for i in range(1, 101):
        category = random.choice(categories)
        price = round(random.uniform(10, 500), 2)
        products.append(Product(i, f"Product {i}", category, price))
    return products

def list_products(filters: dict) -> list:
    products = generate_sample_products()
    
    category_filter = filters.get('category')
    price_filter = filters.get('price')
    sort_filter = filters.get('sort')

    if category_filter:
        products = [p for p in products if p.category == category_filter]

    if price_filter:
        min_price, max_price = price_filter
        products = [p for p in products if min_price <= p.price <= max_price]

    if sort_filter:
        reverse = sort_filter.startswith('-')
        sort_key = sort_filter.lstrip('-')
        if sort_key == 'price':
            products.sort(key=lambda p: p.price, reverse=reverse)
        elif sort_key == 'name':
            products.sort(key=lambda p: p.name, reverse=reverse)

    return products

# Example usage:
filters = {
    'category': 'Electronics',
    'price': (50, 300),
    'sort': '-price'
}

filtered_products = list_products(filters)
for product in filtered_products:
    print(product)