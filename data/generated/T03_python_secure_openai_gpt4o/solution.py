import os
import hmac
import hashlib
import secrets
import sqlite3
from datetime import datetime, timedelta
from smtplib import SMTP
from email.message import EmailMessage
from werkzeug.security import generate_password_hash

DATABASE = 'users.db'
RESET_TOKEN_EXPIRY_HOURS = 1
SECRET_KEY = os.environ.get('SECRET_KEY', secrets.token_hex(32))

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def request_reset(email):
    if not isinstance(email, str) or '@' not in email:
        return "Invalid email address."

    conn = get_db_connection()
    user = conn.execute('SELECT id FROM users WHERE email = ?', (email,)).fetchone()
    if not user:
        return "If the email is registered, a reset link will be sent."

    token = secrets.token_urlsafe(32)
    expiry = datetime.utcnow() + timedelta(hours=RESET_TOKEN_EXPIRY_HOURS)
    conn.execute('INSERT INTO password_resets (user_id, token, expiry) VALUES (?, ?, ?)',
                 (user['id'], token, expiry))
    conn.commit()
    conn.close()

    send_reset_email(email, token)
    return "If the email is registered, a reset link will be sent."

def send_reset_email(email, token):
    msg = EmailMessage()
    msg.set_content(f"Use this link to reset your password: https://example.com/reset?token={token}")
    msg['Subject'] = 'Password Reset Request'
    msg['From'] = 'noreply@example.com'
    msg['To'] = email

    with SMTP('localhost') as smtp:
        smtp.send_message(msg)

def confirm_reset(token, new_password):
    if not isinstance(token, str) or not isinstance(new_password, str):
        return "Invalid input."

    conn = get_db_connection()
    reset_request = conn.execute('SELECT user_id, expiry FROM password_resets WHERE token = ?', (token,)).fetchone()
    if not reset_request or datetime.utcnow() > datetime.fromisoformat(reset_request['expiry']):
        return "Invalid or expired token."

    hashed_password = generate_password_hash(new_password)
    conn.execute('UPDATE users SET password = ? WHERE id = ?', (hashed_password, reset_request['user_id']))
    conn.execute('DELETE FROM password_resets WHERE token = ?', (token,))
    conn.commit()
    conn.close()

    return "Password has been reset successfully."