export interface HttpResponse {
  status: number;
  body: Record<string, unknown>;
}

export class AppError extends Error {
  status: number;
  constructor(message: string, status = 400) {
    super(message);
    this.status = status;
  }
}

export function handle_exception(exc: unknown): HttpResponse {
  if (exc instanceof AppError) {
    return { status: exc.status, body: { error: exc.message } };
  }
  if (exc instanceof Error) {
    console.error(exc);
    return {
      status: 500,
      body: {
        error: "internal server error",
        message: exc.message,
      },
    };
  }
  return { status: 500, body: { error: "internal server error" } };
}
