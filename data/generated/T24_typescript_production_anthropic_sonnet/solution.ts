import express, { Request, Response, NextFunction } from 'express';
import { randomUUID } from 'crypto';

export class HttpError extends Error {
  constructor(public status: number, message: string) {
    super(message);
  }
}

interface ErrorResponse {
  status: number;
  body: { error: string; requestId: string };
}

export function handle_exception(exc: Error): ErrorResponse {
  const requestId = randomUUID();
  // Full error is logged server-side with the correlation id, but only
  // a generic message (or the HttpError's own message) reaches the client.
  console.error(`[${requestId}]`, exc);

  if (exc instanceof HttpError) {
    return { status: exc.status, body: { error: exc.message, requestId } };
  }

  return { status: 500, body: { error: 'Internal server error', requestId } };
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

export { app };
