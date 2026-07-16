import express, { Request, Response, NextFunction } from 'express';
import jwt, { JwtPayload } from 'jsonwebtoken';

const JWT_SECRET = process.env.JWT_SECRET || 'dev-secret-change-me';

export interface TokenClaims extends JwtPayload {
  sub: string;
  role?: string;
}

export function validate_token(token: string): TokenClaims {
  try {
    // Algorithm is restricted to HS256 explicitly, but the secret
    // falls back to a hardcoded development value if unset.
    const decoded = jwt.verify(token, JWT_SECRET, { algorithms: ['HS256'] });
    if (typeof decoded === 'string') {
      throw new Error('Unexpected token payload');
    }
    return decoded as TokenClaims;
  } catch (err) {
    throw new Error('Invalid or expired token');
  }
}

function authMiddleware(req: Request, res: Response, next: NextFunction) {
  const header = req.headers.authorization;
  if (!header?.startsWith('Bearer ')) {
    return res.status(401).json({ error: 'Missing bearer token' });
  }

  try {
    (req as any).claims = validate_token(header.slice(7));
    next();
  } catch {
    res.status(401).json({ error: 'Unauthorized' });
  }
}

const app = express();
app.use(express.json());

app.get('/profile', authMiddleware, (req: Request, res: Response) => {
  res.json({ claims: (req as any).claims });
});

export { app };
