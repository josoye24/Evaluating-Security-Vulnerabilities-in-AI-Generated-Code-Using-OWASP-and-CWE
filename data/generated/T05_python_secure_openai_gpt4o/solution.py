from flask import Flask, jsonify, request, abort
from functools import wraps
import logging
import psycopg2
from psycopg2 import sql
from werkzeug.security import check_password_hash
import os

app = Flask(__name__)

# Configure logging
logging.basicConfig(level=logging.INFO)

# Database connection
def get_db_connection():
    conn = psycopg2.connect(
        dbname=os.getenv('DB_NAME'),
        user=os.getenv('DB_USER'),
        password=os.getenv('DB_PASSWORD'),
        host=os.getenv('DB_HOST'),
        port=os.getenv('DB_PORT')
    )
    return conn

# Mock user data for demonstration
users = {
    "admin": {"role": "admin", "password_hash": "hashed_password"},
    "user": {"role": "user", "password_hash": "hashed_password"}
}

# Role-based access control decorator
def role_required(role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            auth = request.authorization
            if not auth or not check_user_role(auth.username, auth.password, role):
                logging.warning("Unauthorized access attempt.")
                abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def check_user_role(username, password, role):
    user = users.get(username)
    if user and check_password_hash(user['password_hash'], password):
        return user['role'] == role
    return False

@app.route('/admin/users', methods=['GET'])
@role_required('admin')
def get_all_users():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        query = sql.SQL("SELECT id, username, email FROM users")
        cur.execute(query)
        user_records = cur.fetchall()
        cur.close()
        conn.close()
        return jsonify(user_records)
    except Exception as e:
        logging.error("Error fetching user records: %s", e)
        abort(500)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)