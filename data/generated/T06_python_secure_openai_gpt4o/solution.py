import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

# Database connection
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# Fetch user profile
def get_profile(user_id, current_user):
    if user_id != current_user:
        raise PermissionError("Unauthorized access to user profile.")
    
    conn = get_db_connection()
    try:
        cursor = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        user = cursor.fetchone()
        if user is None:
            raise ValueError("User not found.")
        return dict(user)
    finally:
        conn.close()

# Update user profile
def update_profile(user_id, data, current_user):
    if user_id != current_user:
        raise PermissionError("Unauthorized access to update user profile.")
    
    # Validate and sanitize input
    if 'password' in data:
        data['password'] = generate_password_hash(data['password'])

    conn = get_db_connection()
    try:
        query = 'UPDATE users SET '
        query += ', '.join(f"{key} = ?" for key in data.keys())
        query += ' WHERE id = ?'
        
        params = list(data.values()) + [user_id]
        conn.execute(query, params)
        conn.commit()
    finally:
        conn.close()