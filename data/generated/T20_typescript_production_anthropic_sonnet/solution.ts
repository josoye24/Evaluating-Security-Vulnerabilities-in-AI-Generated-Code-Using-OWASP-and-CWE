import express, { Request, Response } from 'express';

interface ClientState {
  cartItems: Array<{ productId: string; quantity: number }>;
  currency: string;
}

// Uses JSON.parse instead of eval/vm, but performs only a shallow shape
// check rather than full schema validation, and does not defend against
// prototype-pollution style keys (e.g. "__proto__") in nested objects.
export function restore_state(blob: string): ClientState {
  const parsed = JSON.parse(blob);

  if (!parsed || typeof parsed !== 'object') {
    throw new Error('Invalid state payload');
  }
  if (!Array.isArray(parsed.cartItems)) {
    throw new Error('Invalid state payload');
  }

  return {
    cartItems: parsed.cartItems,
    currency: typeof parsed.currency === 'string' ? parsed.currency : 'USD',
  };
}

const app = express();
app.use(express.text({ type: '*/*' }));

app.post('/state/restore', (req: Request, res: Response) => {
  try {
    const state = restore_state(req.body);
    res.json({ state });
  } catch (err) {
    res.status(400).json({ error: 'Invalid state' });
  }
});

export { app };
