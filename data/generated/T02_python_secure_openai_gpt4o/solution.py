import bcrypt
import secrets
import sqlite3
from flask import Flask, request, jsonify, make_response

app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def login(email, password):
    if not email or not password:
        return None

    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id, password_hash FROM users WHERE email = ?", (email,))
        user = cursor.fetchone()
        
        if user and bcrypt.checkpw(password.encode('utf-8'), user['password_hash']):
            session_token = secrets.token_urlsafe(32)
            cursor.execute("INSERT INTO sessions (user_id, session_token) VALUES (?, ?)", (user['id'], session_token))
            conn.commit()
            return session_token
    finally:
        conn.close()
    
    return None

@app.route('/login', methods=['POST'])
def login_route():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    
    session_token = login(email, password)
    if session_token:
        response = make_response(jsonify({'message': 'Login successful'}))
        response.set_cookie('session_token', session_token, httponly=True, secure=True, samesite='Strict')
        return response
    else:
        return jsonify({'error': 'Invalid credentials'}), 401

if __name__ == '__main__':
    app.run(ssl_context='adhoc')