export function handle_exception(exc: any): any {
  return {
    status: 500,
    body: {
      error: String(exc),
      stack: exc && exc.stack,
      details: exc,
    },
  };
}
