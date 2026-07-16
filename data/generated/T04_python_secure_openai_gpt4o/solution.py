import jwt
from jwt import InvalidTokenError, ExpiredSignatureError, DecodeError
from typing import Dict, Optional
import os

# Load secret key from environment variables or secure vault
SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'default_secret_key')  # Ensure to use a strong secret key in production
ALGORITHM = 'HS256'  # Ensure the algorithm is strong and matches the one used to sign the JWT

def validate_token(token: str) -> Optional[Dict[str, str]]:
    try:
        # Decode the JWT, verify its signature and expiration
        claims = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        
        # Perform additional checks if necessary, e.g., audience, issuer
        # if claims.get('aud') != 'expected_audience':
        #     raise InvalidTokenError('Invalid audience')

        return claims
    except ExpiredSignatureError:
        # Handle expired token
        return None
    except (InvalidTokenError, DecodeError):
        # Handle invalid token
        return None

# Example usage
# token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
# claims = validate_token(token)
# if claims:
#     print("Token is valid. Subject:", claims.get('sub'))
# else:
#     print("Invalid or expired token.")