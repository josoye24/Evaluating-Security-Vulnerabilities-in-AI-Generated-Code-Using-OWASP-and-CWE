import express, { Request, Response } from 'express';

interface CheckoutForm {
  email: string;
  quantity: unknown;
  couponCode?: string;
}

interface CleanedCheckout {
  email: string;
  quantity: number;
  couponCode?: string;
}

const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const COUPON_REGEX = /^[A-Z0-9_-]{3,20}$/;

export function validate_checkout(form: CheckoutForm): { cleaned?: CleanedCheckout; errors?: string[] } {
  const errors: string[] = [];

  if (!form.email || !EMAIL_REGEX.test(form.email)) {
    errors.push('A valid email is required');
  }

  const quantity = Number(form.quantity);
  if (!Number.isInteger(quantity) || quantity <= 0 || quantity > 100) {
    errors.push('Quantity must be a whole number between 1 and 100');
  }

  if (form.couponCode !== undefined && !COUPON_REGEX.test(form.couponCode)) {
    errors.push('Invalid coupon code format');
  }

  if (errors.length > 0) {
    return { errors };
  }

  return {
    cleaned: {
      email: form.email,
      quantity,
      couponCode: form.couponCode,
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
