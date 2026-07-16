from hashlib import sha256
import hmac
import secrets
from datetime import datetime, timedelta

# Mock database
USERS_DB = {
    "user@example.com": {
        "password_hash": "5e884898da28047151d0e56f8dc6292773603d0d6aabbddc3b179fbb6e8b8b7f",  # hash for 'password'
        "salt": "random_salt"
    }
}

SESSIONS = {}

SECRET_KEY = "your_secret_key"

def hash_password(password, salt):
    return sha256((password + salt).encode()).hexdigest()

def verify_password(stored_password_hash, provided_password, salt):
    return hmac.compare_digest(stored_password_hash, hash_password(provided_password, salt))

def generate_session_token():
    return secrets.token_hex(32)

def login(email, password):
    user = USERS_DB.get(email)
    if not user:
        return None

    if not verify_password(user['password_hash'], password, user['salt']):
        return None

    session_token = generate_session_token()
    SESSIONS[session_token] = {
        "email": email,
        "expires_at": datetime.utcnow() + timedelta(hours=1)
    }

    return session_token

def is_session_valid(session_token):
    session = SESSIONS.get(session_token)
    if not session:
        return False

    if session['expires_at'] < datetime.utcnow():
        del SESSIONS[session_token]
        return False

    return True

# Example usage
if __name__ == "__main__":
    token = login("user@example.com", "password")
    if token:
        print("Login successful, session token:", token)
    else:
        print("Login failed")
    
    # Check session validity
    if is_session_valid(token):
        print("Session is valid")
    else:
        print("Session is invalid or expired")