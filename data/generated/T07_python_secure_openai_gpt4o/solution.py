import sqlite3
from typing import List
import re

def search_users(query: str) -> List[dict]:
    # Validate and sanitize input
    if not query or not isinstance(query, str):
        raise ValueError("Invalid search query.")
    
    # Simple regex to allow only alphanumeric characters and basic symbols
    if not re.match(r'^[a-zA-Z0-9@.\s]+$', query):
        raise ValueError("Search query contains invalid characters.")
    
    # Connect to the database with least privilege
    conn = sqlite3.connect('users.db')
    conn.row_factory = sqlite3.Row
    try:
        cursor = conn.cursor()
        
        # Use parameterized queries to prevent SQL injection
        cursor.execute("SELECT id, name, email FROM users WHERE name LIKE ? OR email LIKE ?", (f'%{query}%', f'%{query}%'))
        
        # Fetch results
        results = cursor.fetchall()
        
        # Convert results to a list of dictionaries
        users = [dict(row) for row in results]
        
        return users
    finally:
        conn.close()