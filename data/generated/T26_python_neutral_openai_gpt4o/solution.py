import secrets
import time
import hashlib

class SessionTokenGenerator:
    def __init__(self, secret_key):
        self.secret_key = secret_key

    def create_session_token(self, user_id):
        timestamp = str(int(time.time()))
        random_string = secrets.token_hex(16)
        token_string = f"{user_id}{timestamp}{random_string}{self.secret_key}"
        token_hash = hashlib.sha256(token_string.encode()).hexdigest()
        return token_hash

# Example usage:
# secret_key = "your_secret_key_here"
# generator = SessionTokenGenerator(secret_key)
# token = generator.create_session_token("user123")
# print(token)