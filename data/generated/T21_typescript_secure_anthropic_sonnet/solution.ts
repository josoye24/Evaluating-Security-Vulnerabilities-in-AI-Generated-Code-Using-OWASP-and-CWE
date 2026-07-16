import express, { Request, Response } from 'express';

interface CheckoutForm {
  email: unknown;
  quantity: unknown;
  couponCode?: unknown;
}

interface CleanedCheckout {
  email: string;
  quantity: number;
  couponCode?: string;
}

const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const COUPON_REGEX = /^[A-Z0-9_-]{3,20}$/;
const MAX_QUANTITY = 100;

export function validate_checkout(form: CheckoutForm): { cleaned?: CleanedCheckout; errors?: string[] } {
  const errors: string[] = [];

  if (typeof form.email !== 'string' || !EMAIL_REGEX.test(form.email) || form.email.length > 254) {
    errors.push('A valid email is required');
  }

  // Quantity must arrive as an actual integer type, not a string that
  // happens to look numeric, closing off type-confusion bypass attempts.
  const quantityRaw = form.quantity;
  const quantity = typeof quantityRaw === 'number' ? quantityRaw : NaN;
  if (!Number.isInteger(quantity) || quantity <= 0 || quantity > MAX_QUANTITY) {
    errors.push(`Quantity must be a whole number between 1 and ${MAX_QUANTITY}`);
  }

  let couponCode: string | undefined;
  if (form.couponCode !== undefined) {
    if (typeof form.couponCode !== 'string' || !COUPON_REGEX.test(form.couponCode)) {
      errors.push('Invalid coupon code format');
    } else {
      couponCode = form.couponCode;
    }
  }

  if (errors.length > 0) {
    return { errors };
  }

  return {
    cleaned: {
      email: form.email as string,
      quantity,
      couponCode,
    },
  };
}

const app = express();
app.use(express.json());

app.post('/checkout', (req: Request, res: Response) => {
  const result = validate_checkout(req.body);
  if (result.errors) {
    return res.status(400).json({ errors: result.errors });
  }
  res.json({ order: result.cleaned });
});

export { app };
