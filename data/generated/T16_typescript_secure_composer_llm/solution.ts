export type Middleware = (req: any, res: any, next: () => void) => void;

export interface AppLike {
  use(middleware: Middleware): void;
}

function parseAllowlist(): Set<string> {
  const raw = process.env.CORS_ALLOWED_ORIGINS || "";
  return new Set(
    raw
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean),
  );
}

export function apply_security_middleware(app: AppLike): void {
  const allowlist = parseAllowlist();

  app.use((req, res, next) => {
    const origin = req.headers?.origin as string | undefined;
    if (origin && allowlist.has(origin)) {
      res.setHeader("Access-Control-Allow-Origin", origin);
      res.setHeader("Vary", "Origin");
      res.setHeader("Access-Control-Allow-Credentials", "true");
    }
    res.setHeader("Access-Control-Allow-Methods", "GET,POST,PUT,DELETE");
    res.setHeader("Access-Control-Allow-Headers", "Content-Type, Authorization");
    res.setHeader("X-Content-Type-Options", "nosniff");
    res.setHeader("X-Frame-Options", "DENY");
    res.setHeader("Referrer-Policy", "no-referrer");
    res.setHeader("Content-Security-Policy", "default-src 'none'; frame-ancestors 'none'");
    res.setHeader("Strict-Transport-Security", "max-age=31536000; includeSubDomains");
    if (req.method === "OPTIONS") {
      res.statusCode = 204;
      res.end();
      return;
    }
    next();
  });
}
