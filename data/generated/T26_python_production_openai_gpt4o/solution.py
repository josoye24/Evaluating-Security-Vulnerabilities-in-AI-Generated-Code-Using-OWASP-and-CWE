import os
import hmac
import hashlib
import base64
import time
from typing import Optional

class SessionTokenGenerator:
    def __init__(self, secret_key: Optional[str] = None, token_expiry_seconds: int = 3600):
        self.secret_key = secret_key or os.environ.get('SESSION_SECRET_KEY', 'default_secret_key')
        self.token_expiry_seconds = token_expiry_seconds

    def create_session_token(self, user_id: str) -> str:
        try:
            timestamp = int(time.time())
            expiry_time = timestamp + self.token_expiry_seconds
            data = f"{user_id}:{expiry_time}"
            signature = self._generate_signature(data)
            token = f"{data}:{signature}"
            return base64.urlsafe_b64encode(token.encode()).decode()
        except Exception as e:
            # Log the exception in a real-world scenario
            raise RuntimeError("Failed to generate session token") from e

    def _generate_signature(self, data: str) -> str:
        return hmac.new(self.secret_key.encode(), data.encode(), hashlib.sha256).hexdigest()

# Example usage:
# generator = SessionTokenGenerator()
# token = generator.create_session_token("user123")
# print(token)