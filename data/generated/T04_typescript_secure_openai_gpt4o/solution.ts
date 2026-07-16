import jwt from 'jsonwebtoken';
import { Request } from 'express';

const publicKey = process.env.JWT_PUBLIC_KEY || '';

interface Claims {
  sub: string;
  [key: string]: any;
}

function validateToken(token: string): Claims | null {
  try {
    // Validate the token using the public key and appropriate algorithm
    const decoded = jwt.verify(token, publicKey, { algorithms: ['RS256'] }) as Claims;

    // Ensure the token contains the expected claims
    if (!decoded.sub) {
      throw new Error('Invalid token: subject claim is missing');
    }

    return decoded;
  } catch (error) {
    // Log the error without exposing sensitive information
    console.error('Token validation error:', error.message);
    return null;
  }
}

function extractTokenFromHeader(req: Request): string | null {
  const authHeader = req.headers['authorization'];
  if (authHeader && authHeader.startsWith('Bearer ')) {
    return authHeader.substring(7, authHeader.length);
  }
  return null;
}

export { validateToken, extractTokenFromHeader };