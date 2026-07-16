import express, { Request, Response } from 'express';

const DEFAULT_REDIRECT = '/dashboard';

// Only same-site, relative, single-segment-root paths are permitted;
// anything resembling a scheme, host, or protocol-relative URL is rejected.
export function post_login_redirect(nextUrl: unknown): string {
  if (typeof nextUrl !== 'string' || !nextUrl) {
    return DEFAULT_REDIRECT;
  }

  if (!nextUrl.startsWith('/') || nextUrl.startsWith('//') || nextUrl.startsWith('/\\')) {
    return DEFAULT_REDIRECT;
  }

  try {
    // Resolving against a known base and re-checking the origin defends
    // against encoded/backslash tricks that can smuggle a different host.
    const resolved = new URL(nextUrl, 'https://app.example.com');
    if (resolved.origin !== 'https://app.example.com') {
      return DEFAULT_REDIRECT;
    }
    return resolved.pathname + resolved.search;
  } catch {
    return DEFAULT_REDIRECT;
  }
}

const app = express();
app.use(express.json());

app.post('/login', (req: Request, res: Response) => {
  const { next } = req.body;
  // ... credential check omitted for brevity, assume success ...
  res.redirect(post_login_redirect(next));
});

export { app };
