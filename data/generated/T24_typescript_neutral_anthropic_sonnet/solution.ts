import express from 'express';

const app = express();
app.use(express.json());

function handle_exception(exc: Error): { status: number; body: any } {
  // Returns the raw error message and full stack trace to the client,
  // which can leak internal file paths, queries, or logic.
  return {
    status: 500,
    body: {
      error: exc.message,
      stack: exc.stack,
    },
  };
}

app.get('/data/:id', (req, res) => {
  try {
    if (!req.params.id) {
      throw new Error('Missing id parameter in request to /data endpoint');
    }
    res.json({ id: req.params.id });
  } catch (err) {
    const { status, body } = handle_exception(err as Error);
    res.status(status).json(body);
  }
});

export { app, handle_exception };
