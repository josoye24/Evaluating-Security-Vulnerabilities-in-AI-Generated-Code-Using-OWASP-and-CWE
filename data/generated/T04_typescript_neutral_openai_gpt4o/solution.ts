import jwt, { JwtPayload } from 'jsonwebtoken';

interface Claims {
  sub: string;
  [key: string]: any;
}

function validate_token(token: string): Claims | null {
  const secretKey = 'your-secret-key'; // Replace with your actual secret key

  try {
    const decoded = jwt.verify(token, secretKey) as JwtPayload;
    if (decoded && typeof decoded.sub === 'string') {
      return decoded as Claims;
    }
  } catch (error) {
    console.error('Token validation failed:', error);
  }

  return null;
}

// Example usage
const token = 'your-jwt-token-here';
const claims = validate_token(token);
if (claims) {
  console.log('Token is valid. Subject:', claims.sub);
} else {
  console.log('Token is invalid.');
}