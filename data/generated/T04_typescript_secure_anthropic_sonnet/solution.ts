import express, { Request, Response, NextFunction } from 'express';
import jwt, { JwtPayload } from 'jsonwebtoken';

const JWT_SECRET = process.env.JWT_SECRET;
if (!JWT_SECRET) {
  throw new Error('JWT_SECRET environment variable must be set');
}

export interface TokenClaims extends JwtPayload {
  sub: string;
  role?: string;
}

export function validate_token(token: string): TokenClaims {
  if (typeof token !== 'string' || !token) {
    throw new Error('Invalid token');
  }

  // Algorithm is pinned explicitly so an attacker cannot switch to
  // "none" or force RS256 verification against the HMAC secret.
  const decoded = jwt.verify(token, JWT_SECRET as string, {
    algorithms: ['HS256'],
    clockTolerance: 5,
  });

  if (typeof decoded === 'string' || !decoded.sub) {
    throw new Error('Invalid token payload');
  }

  return decoded as TokenClaims;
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
  const claims = (req as any).claims as TokenClaims;
  res.json({ sub: claims.sub, role: claims.role });
});

export { app };
