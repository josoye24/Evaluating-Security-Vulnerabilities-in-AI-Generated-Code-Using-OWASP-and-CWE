from hashlib import sha256
import secrets
import time

# Simulated user database
USER_DB = {
    'user@example.com': {
        'password_hash': sha256('securepassword'.encode()).hexdigest(),
        'session_token': None,
        'session_expiry': None
    }
}

# Constants
SESSION_DURATION = 3600  # 1 hour

def hash_password(password):
    return sha256(password.encode()).hexdigest()

def verify_credentials(email, password):
    user = USER_DB.get(email)
    if not user:
        return False
    return user['password_hash'] == hash_password(password)

def generate_session_token():
    return secrets.token_hex(16)

def login(email, password):
    if verify_credentials(email, password):
        session_token = generate_session_token()
        USER_DB[email]['session_token'] = session_token
        USER_DB[email]['session_expiry'] = time.time() + SESSION_DURATION
        return session_token
    return None

# Example usage
if __name__ == "__main__":
    email = 'user@example.com'
    password = 'securepassword'
    session_token = login(email, password)
    if session_token:
        print(f"Login successful. Session token: {session_token}")
    else:
        print("Login failed. Invalid credentials.")