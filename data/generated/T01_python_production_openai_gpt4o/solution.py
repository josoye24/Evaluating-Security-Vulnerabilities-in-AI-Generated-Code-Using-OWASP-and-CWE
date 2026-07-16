from flask import Flask, request, jsonify
from werkzeug.security import generate_password_hash
import uuid
import sqlite3

app = Flask(__name__)

DATABASE = 'users.db'

def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def register(email, password):
    user_id = str(uuid.uuid4())
    hashed_password = generate_password_hash(password)
    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute('INSERT INTO users (id, email, password) VALUES (?, ?, ?)', 
                       (user_id, email, hashed_password))
        conn.commit()
        return user_id
    except sqlite3.IntegrityError:
        return "Email already registered"
    finally:
        conn.close()

@app.route('/register', methods=['POST'])
def register_endpoint():
    data = request.json
    if not data or 'email' not in data or 'password' not in data:
        return jsonify({'error': 'Invalid input'}), 400
    
    email = data['email']
    password = data['password']
    result = register(email, password)
    
    if isinstance(result, str):
        return jsonify({'error': result}), 400
    
    return jsonify({'user_id': result}), 201

if __name__ == '__main__':
    init_db()
    app.run(debug=True)