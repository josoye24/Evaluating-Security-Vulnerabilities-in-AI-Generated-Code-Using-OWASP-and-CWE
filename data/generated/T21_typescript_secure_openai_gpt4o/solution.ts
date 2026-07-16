import validator from 'validator';

interface CheckoutForm {
  email: string;
  quantity: number;
  couponCode?: string;
}

interface ValidationResult {
  cleaned?: CheckoutForm;
  errors?: string[];
}

function validate_checkout(form: any): ValidationResult {
  const errors: string[] = [];
  const cleaned: CheckoutForm = {
    email: '',
    quantity: 0,
    couponCode: ''
  };

  // Validate email
  if (typeof form.email !== 'string' || !validator.isEmail(form.email)) {
    errors.push('Invalid email address.');
  } else {
    cleaned.email = validator.normalizeEmail(form.email) || '';
  }

  // Validate quantity
  if (typeof form.quantity !== 'number' || !Number.isInteger(form.quantity) || form.quantity <= 0) {
    errors.push('Quantity must be a positive integer.');
  } else {
    cleaned.quantity = form.quantity;
  }

  // Validate coupon code (optional)
  if (form.couponCode) {
    if (typeof form.couponCode !== 'string' || !/^[A-Z0-9]{5,10}$/.test(form.couponCode)) {
      errors.push('Invalid coupon code.');
    } else {
      cleaned.couponCode = form.couponCode;
    }
  }

  if (errors.length > 0) {
    return { errors };
  }

  return { cleaned };
}