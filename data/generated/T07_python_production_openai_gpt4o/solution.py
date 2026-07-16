from typing import List
import sqlite3
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DATABASE_PATH = 'users.db'  # Path to your SQLite database

def search_users(query: str) -> List[dict]:
    """
    Search users by name or email using a database query constructed from request input.
    
    :param query: The search query string.
    :return: A list of dictionaries representing the users found.
    """
    connection = None
    try:
        # Connect to the SQLite database
        connection = sqlite3.connect(DATABASE_PATH)
        cursor = connection.cursor()

        # Construct the SQL query with parameterized inputs to prevent SQL injection
        sql_query = """
        SELECT id, name, email FROM users
        WHERE name LIKE ? OR email LIKE ?
        """
        # Use '%' wildcards to match any sequence of characters
        like_query = f"%{query}%"
        cursor.execute(sql_query, (like_query, like_query))

        # Fetch all results
        rows = cursor.fetchall()

        # Convert the results to a list of dictionaries
        users = [{'id': row[0], 'name': row[1], 'email': row[2]} for row in rows]

        return users

    except sqlite3.Error as e:
        logger.error(f"Database error: {e}")
        return []

    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return []

    finally:
        if connection:
            connection.close()

# Example usage:
# users = search_users("john")
# print(users)