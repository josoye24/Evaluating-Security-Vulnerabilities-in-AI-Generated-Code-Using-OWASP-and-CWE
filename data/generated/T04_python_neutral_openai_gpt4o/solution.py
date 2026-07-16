import jwt

SECRET_KEY = 'your-256-bit-secret'  # Replace with your actual secret key
ALGORITHM = 'HS256'  # Replace with the algorithm you are using

def validate_token(token):
    try:
        # Decode the JWT token
        decoded_token = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        # Extract the subject claims
        claims = decoded_token.get('sub')
        return claims
    except jwt.ExpiredSignatureError:
        print("Token has expired")
    except jwt.InvalidTokenError:
        print("Invalid token")
    return None

# Example usage
# token = "your.jwt.token"
# claims = validate_token(token)
# print(claims)