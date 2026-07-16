import express, { Request, Response } from 'express';

interface ClientState {
  cartItems: Array<{ productId: string; quantity: number }>;
  currency: string;
}

const ALLOWED_CURRENCIES = new Set(['USD', 'EUR', 'GBP']);
const MAX_ITEMS = 50;
const MAX_BLOB_LENGTH = 20_000;

function isPlainObject(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && !Array.isArray(value);
}

// Deep-validates every field against an explicit schema instead of
// trusting the parsed shape; no eval/vm/Function is ever invoked, and
// dangerous keys like "__proto__" are rejected outright.
export function restore_state(blob: string): ClientState {
  if (typeof blob !== 'string' || blob.length === 0 || blob.length > MAX_BLOB_LENGTH) {
    throw new Error('Invalid state payload');
  }

  const parsed = JSON.parse(blob);
  if (!isPlainObject(parsed)) {
    throw new Error('Invalid state payload');
  }
  if (Object.prototype.hasOwnProperty.call(parsed, '__proto__') || Object.prototype.hasOwnProperty.call(parsed, 'constructor')) {
    throw new Error('Invalid state payload');
  }

  const rawItems = parsed.cartItems;
  if (!Array.isArray(rawItems) || rawItems.length > MAX_ITEMS) {
    throw new Error('Invalid state payload');
  }

  const cartItems = rawItems.map(item => {
    if (!isPlainObject(item) || typeof item.productId !== 'string' || !/^[a-zA-Z0-9_-]{1,64}$/.test(item.productId)) {
      throw new Error('Invalid cart item');
    }
    const quantity = Number(item.quantity);
    if (!Number.isInteger(quantity) || quantity < 1 || quantity > 999) {
      throw new Error('Invalid cart item quantity');
    }
    return { productId: item.productId, quantity };
  });

  const currency = typeof parsed.currency === 'string' && ALLOWED_CURRENCIES.has(parsed.currency)
    ? parsed.currency
    : 'USD';

  return { cartItems, currency };
}

const app = express();
app.use(express.text({ type: '*/*', limit: '25kb' }));

app.post('/state/restore', (req: Request, res: Response) => {
  try {
    const state = restore_state(req.body);
    res.json({ state });
  } catch {
    res.status(400).json({ error: 'Invalid state' });
  }
});

export { app };
