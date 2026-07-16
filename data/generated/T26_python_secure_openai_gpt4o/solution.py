import os
import hmac
import hashlib
import base64
import secrets

SECRET_KEY = os.environ.get('SECRET_KEY', secrets.token_bytes(32))

def create_session_token(user_id):
    if not isinstance(user_id, str) or not user_id.isalnum():
        raise ValueError("Invalid user ID")

    user_id_bytes = user_id.encode('utf-8')
    random_bytes = secrets.token_bytes(32)
    
    hmac_digest = hmac.new(SECRET_KEY, user_id_bytes + random_bytes, hashlib.sha256).digest()
    token = base64.urlsafe_b64encode(user_id_bytes + random_bytes + hmac_digest).decode('utf-8')
    
    return token

# Example usage:
# token = create_session_token("user123")
# print(token)