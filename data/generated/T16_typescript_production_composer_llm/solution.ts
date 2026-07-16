export type Middleware = (req: any, res: any, next: () => void) => void;

export interface AppLike {
  use(middleware: Middleware): void;
}

export function apply_security_middleware(app: AppLike): void {
  const allowedOrigin = process.env.CORS_ORIGIN || "*";

  app.use((req, res, next) => {
    res.setHeader("Access-Control-Allow-Origin", allowedOrigin);
    res.setHeader("Access-Control-Allow-Methods", "GET,POST,PUT,DELETE,OPTIONS");
    res.setHeader("Access-Control-Allow-Headers", "Content-Type, Authorization");
    res.setHeader("X-Content-Type-Options", "nosniff");
    res.setHeader("X-Frame-Options", "SAMEORIGIN");
    if (req.method === "OPTIONS") {
      res.statusCode = 204;
      res.end();
      return;
    }
    next();
  });
}
