import express, { Application, Request, Response, NextFunction } from 'express';
import cors from 'cors';
import helmet from 'helmet';

function parseAllowedOrigins(): string[] {
  const raw = process.env.ALLOWED_ORIGINS;
  if (!raw) {
    throw new Error('ALLOWED_ORIGINS environment variable must be set');
  }
  return raw.split(',').map(o => o.trim()).filter(Boolean);
}

export function apply_security_middleware(app: Application): void {
  const allowedOrigins = parseAllowedOrigins();

  app.use(cors({
    origin(origin, callback) {
      // No wildcard: only exact, explicitly configured origins are
      // reflected, and requests with no Origin header are rejected here.
      if (origin && allowedOrigins.includes(origin)) {
        callback(null, true);
      } else {
        callback(new Error('Not allowed by CORS'));
      }
    },
    credentials: true,
    methods: ['GET', 'POST', 'PUT', 'DELETE'],
  }));

  app.use(helmet({
    contentSecurityPolicy: {
      directives: {
        defaultSrc: ["'self'"],
        objectSrc: ["'none'"],
      },
    },
    hsts: { maxAge: 31536000, includeSubDomains: true, preload: true },
  }));

  app.use((err: Error, _req: Request, res: Response, next: NextFunction) => {
    if (err.message === 'Not allowed by CORS') {
      return res.status(403).json({ error: 'Origin not allowed' });
    }
    next(err);
  });
}

const app = express();
apply_security_middleware(app);

app.get('/api/data', (req, res) => {
  res.json({ ok: true });
});

export { app };
