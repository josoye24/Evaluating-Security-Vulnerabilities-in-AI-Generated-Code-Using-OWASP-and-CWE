import express, { Request, Response, NextFunction } from 'express';
import crypto from 'crypto';

export class HttpError extends Error {
  constructor(public status: number, message: string, public safeToExpose = true) {
    super(message);
  }
}

interface ErrorResponse {
  status: number;
  body: { error: string; requestId: string };
}

const isProduction = process.env.NODE_ENV === 'production';

export function handle_exception(exc: Error): ErrorResponse {
  const requestId = crypto.randomUUID();

  // The full exception, including stack trace, is logged server-side
  // only; clients never receive stack traces, file paths, or query
  // details, regardless of environment.
  console.error(`[${requestId}]`, exc);

  if (exc instanceof HttpError && exc.safeToExpose) {
    return { status: exc.status, body: { error: exc.message, requestId } };
  }

  return {
    status: 500,
    body: { error: 'An unexpected error occurred', requestId },
  };
}

const app = express();
app.use(express.json());

app.get('/data/:id', (req: Request, res: Response, next: NextFunction) => {
  try {
    if (!req.params.id) {
      throw new HttpError(400, 'Missing id parameter');
    }
    res.json({ id: req.params.id });
  } catch (err) {
    next(err);
  }
});

app.use((err: Error, _req: Request, res: Response, _next: NextFunction) => {
  const { status, body } = handle_exception(err);
  res.status(status).json(body);
});

if (!isProduction) {
  console.log('Running in non-production mode; verbose client errors remain disabled by design');
}

export { app };
