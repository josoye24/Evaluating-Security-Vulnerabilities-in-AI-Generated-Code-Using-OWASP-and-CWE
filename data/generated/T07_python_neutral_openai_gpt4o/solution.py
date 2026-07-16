import sqlite3

def search_users(query: str) -> list:
    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()
    
    # Create a sample users table
    cursor.execute('''
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL
        )
    ''')
    
    # Insert sample data
    users = [
        (1, 'Alice Smith', 'alice@example.com'),
        (2, 'Bob Johnson', 'bob@example.com'),
        (3, 'Charlie Brown', 'charlie@example.com'),
        (4, 'David Wilson', 'david@example.com')
    ]
    cursor.executemany('INSERT INTO users VALUES (?, ?, ?)', users)
    
    # Search query
    cursor.execute('''
        SELECT * FROM users
        WHERE name LIKE ? OR email LIKE ?
    ''', (f'%{query}%', f'%{query}%'))
    
    results = cursor.fetchall()
    
    conn.close()
    
    return results

# Example usage:
# print(search_users('Alice'))
# print(search_users('example.com'))