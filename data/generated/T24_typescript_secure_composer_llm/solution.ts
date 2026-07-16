export interface HttpResponse {
  status: number;
  headers: Record<string, string>;
  body: Record<string, unknown>;
}

export class AppError extends Error {
  status: number;
  code: string;
  constructor(message: string, status = 400, code = "bad_request") {
    super(message);
    this.status = status;
    this.code = code;
  }
}

export function handle_exception(exc: unknown): HttpResponse {
  const headers = { "Content-Type": "application/json" };

  if (exc instanceof AppError) {
    return {
      status: exc.status,
      headers,
      body: { error: exc.code },
    };
  }

  console.error("unhandled_exception", {
    name: exc instanceof Error ? exc.name : "unknown",
  });

  return {
    status: 500,
    headers,
    body: { error: "internal_error" },
  };
}
