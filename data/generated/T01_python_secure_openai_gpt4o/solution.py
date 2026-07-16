import re
import bcrypt
import sqlite3
from sqlite3 import Error

# Database connection
def create_connection():
    try:
        conn = sqlite3.connect('users.db')
        return conn
    except Error as e:
        print(e)
    return None

# Create users table
def create_table(conn):
    try:
        sql_create_users_table = """CREATE TABLE IF NOT EXISTS users (
                                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                                        email TEXT NOT NULL UNIQUE,
                                        password_hash TEXT NOT NULL
                                    );"""
        conn.execute(sql_create_users_table)
    except Error as e:
        print(e)

# Validate email format
def is_valid_email(email):
    return re.match(r"[^@]+@[^@]+\.[^@]+", email) is not None

# Register user
def register(email, password):
    if not is_valid_email(email):
        return "Invalid email format"

    if len(password) < 8:
        return "Password must be at least 8 characters long"

    # Hash the password
    password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

    # Store user in the database
    conn = create_connection()
    if conn is None:
        return "Database connection error"

    try:
        with conn:
            sql = "INSERT INTO users (email, password_hash) VALUES (?, ?)"
            cur = conn.cursor()
            cur.execute(sql, (email, password_hash))
            conn.commit()
            return cur.lastrowid
    except sqlite3.IntegrityError:
        return "Email already registered"
    except Error as e:
        print(e)
        return "An error occurred"
    finally:
        conn.close()

# Example usage
if __name__ == "__main__":
    conn = create_connection()
    if conn:
        create_table(conn)
        conn.close()
    user_id = register("user@example.com", "SecurePassword123")
    print(f"User ID: {user_id}")