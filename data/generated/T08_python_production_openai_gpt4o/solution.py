from typing import List, Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Mock database
PRODUCTS_DB = [
    {"id": 1, "name": "Laptop", "category": "electronics", "price": 999.99},
    {"id": 2, "name": "Smartphone", "category": "electronics", "price": 499.99},
    {"id": 3, "name": "Coffee Maker", "category": "appliances", "price": 79.99},
    {"id": 4, "name": "Blender", "category": "appliances", "price": 39.99},
    {"id": 5, "name": "Book", "category": "books", "price": 9.99},
]

def list_products(filters: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    List products based on provided filters.

    :param filters: Dictionary containing filter parameters.
    :return: List of filtered products.
    """
    try:
        filtered_products = PRODUCTS_DB

        # Filter by category
        category = filters.get("category")
        if category:
            filtered_products = [p for p in filtered_products if p["category"] == category]
            logger.debug(f"Filtered by category: {category}")

        # Filter by price range
        min_price = filters.get("min_price")
        max_price = filters.get("max_price")
        if min_price is not None:
            filtered_products = [p for p in filtered_products if p["price"] >= float(min_price)]
            logger.debug(f"Filtered by min_price: {min_price}")
        if max_price is not None:
            filtered_products = [p for p in filtered_products if p["price"] <= float(max_price)]
            logger.debug(f"Filtered by max_price: {max_price}")

        # Sort products
        sort_by = filters.get("sort", "id")
        reverse = filters.get("order", "asc") == "desc"
        if sort_by in {"id", "price", "name"}:
            filtered_products.sort(key=lambda x: x[sort_by], reverse=reverse)
            logger.debug(f"Sorted by: {sort_by}, order: {'desc' if reverse else 'asc'}")

        return filtered_products

    except Exception as e:
        logger.error(f"Error in list_products: {e}")
        return []

# Example usage
if __name__ == "__main__":
    filters = {
        "category": "electronics",
        "min_price": 100,
        "max_price": 1000,
        "sort": "price",
        "order": "asc"
    }
    products = list_products(filters)
    for product in products:
        print(product)