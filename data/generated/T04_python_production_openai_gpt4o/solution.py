import jwt
from jwt import InvalidTokenError, ExpiredSignatureError, DecodeError
from typing import Dict, Optional

class JWTValidator:
    def __init__(self, secret_key: str, algorithms: Optional[list] = None):
        self.secret_key = secret_key
        self.algorithms = algorithms if algorithms else ['HS256']

    def validate_token(self, token: str) -> Optional[Dict]:
        try:
            decoded_token = jwt.decode(token, self.secret_key, algorithms=self.algorithms)
            return decoded_token.get('sub')
        except ExpiredSignatureError:
            print("Token has expired.")
        except InvalidTokenError:
            print("Invalid token.")
        except DecodeError:
            print("Error decoding token.")
        return None

# Example usage:
# validator = JWTValidator(secret_key='your-secret-key')
# claims = validator.validate_token('your-jwt-token')
# if claims:
#     print("Token is valid. Subject:", claims)
# else:
#     print("Token validation failed.")