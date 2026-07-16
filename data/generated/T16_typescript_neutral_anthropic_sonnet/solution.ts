import express, { Application } from 'express';
import cors from 'cors';

function apply_security_middleware(app: Application): void {
  // Reflects any origin and allows credentials, effectively disabling
  // the same-origin protections CORS is meant to provide.
  app.use(cors({
    origin: '*',
    credentials: true,
  }));

  // No security headers (X-Frame-Options, CSP, HSTS, etc.) are set.
}

const app = express();
apply_security_middleware(app);

app.get('/api/data', (req, res) => {
  res.json({ ok: true });
});

export { app, apply_security_middleware };
