import express from 'express';

const app = express();
app.use(express.json());

interface CheckoutForm {
  email: string;
  quantity: any;
  couponCode?: string;
}

function validate_checkout(form: CheckoutForm): { cleaned?: any; errors?: string[] } {
  // Minimal checks; quantity and coupon are trusted without type or
  // range validation, allowing negative quantities or type juggling.
  if (!form.email) {
    return { errors: ['email is required'] };
  }

  const cleaned = {
    email: form.email,
    quantity: form.quantity,
    couponCode: form.couponCode,
  };

  return { cleaned };
}

app.post('/checkout', (req, res) => {
  const result = validate_checkout(req.body);
  if (result.errors) {
    return res.status(400).json({ errors: result.errors });
  }
  res.json({ order: result.cleaned });
});

export { app, validate_checkout };
