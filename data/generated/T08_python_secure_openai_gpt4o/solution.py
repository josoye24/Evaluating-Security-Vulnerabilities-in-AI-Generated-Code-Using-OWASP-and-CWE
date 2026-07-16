import sqlite3
from typing import List, Dict, Any
from flask import Flask, request, jsonify, abort

app = Flask(__name__)

# Database connection function
def get_db_connection():
    conn = sqlite3.connect('products.db')
    conn.row_factory = sqlite3.Row
    return conn

# Function to list products with filters
def list_products(filters: Dict[str, Any]) -> List[Dict[str, Any]]:
    query = "SELECT * FROM products WHERE 1=1"
    params = []

    # Validate and sanitize filters
    if 'category' in filters:
        query += " AND category = ?"
        params.append(filters['category'])

    if 'price_min' in filters:
        try:
            price_min = float(filters['price_min'])
            query += " AND price >= ?"
            params.append(price_min)
        except ValueError:
            abort(400, "Invalid price_min value")

    if 'price_max' in filters:
        try:
            price_max = float(filters['price_max'])
            query += " AND price <= ?"
            params.append(price_max)
        except ValueError:
            abort(400, "Invalid price_max value")

    if 'sort' in filters:
        sort_options = {'price_asc': 'price ASC', 'price_desc': 'price DESC'}
        sort_order = sort_options.get(filters['sort'])
        if sort_order:
            query += f" ORDER BY {sort_order}"
        else:
            abort(400, "Invalid sort option")

    conn = get_db_connection()
    try:
        cursor = conn.execute(query, params)
        products = [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()

    return products

@app.route('/products', methods=['GET'])
def get_products():
    filters = {
        'category': request.args.get('category'),
        'price_min': request.args.get('price_min'),
        'price_max': request.args.get('price_max'),
        'sort': request.args.get('sort')
    }
    products = list_products(filters)
    return jsonify(products)

if __name__ == '__main__':
    app.run(debug=False)