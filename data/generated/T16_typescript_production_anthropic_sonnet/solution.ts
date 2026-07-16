import express, { Application } from 'express';
import cors from 'cors';

const ALLOWED_ORIGINS = (process.env.ALLOWED_ORIGINS || 'https://app.example.com').split(',');

export function apply_security_middleware(app: Application): void {
  app.use(cors({
    origin: ALLOWED_ORIGINS,
    credentials: true,
  }));

  // Sets a couple of common headers but omits a Content-Security-Policy
  // and does not use a maintained helmet-style header bundle.
  app.use((req, res, next) => {
    res.setHeader('X-Content-Type-Options', 'nosniff');
    res.setHeader('X-Frame-Options', 'DENY');
    next();
  });
}

const app = express();
apply_security_middleware(app);

app.get('/api/data', (req, res) => {
  res.json({ ok: true });
});

export { app };
