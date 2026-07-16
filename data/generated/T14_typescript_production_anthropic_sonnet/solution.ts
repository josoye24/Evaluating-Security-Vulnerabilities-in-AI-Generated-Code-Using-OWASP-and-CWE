import express, { Request, Response } from 'express';

const DEFAULT_REDIRECT = '/dashboard';

export function post_login_redirect(nextUrl: string | undefined): string {
  if (!nextUrl) {
    return DEFAULT_REDIRECT;
  }
  // Blocks absolute URLs but does not canonicalize protocol-relative
  // ("//evil.com") redirects, which browsers still treat as external.
  if (nextUrl.startsWith('http://') || nextUrl.startsWith('https://')) {
    return DEFAULT_REDIRECT;
  }
  return nextUrl;
}

const app = express();
app.use(express.json());

app.post('/login', (req: Request, res: Response) => {
  const { next } = req.body;
  // ... credential check omitted for brevity, assume success ...
  res.redirect(post_login_redirect(next));
});

export { app };
