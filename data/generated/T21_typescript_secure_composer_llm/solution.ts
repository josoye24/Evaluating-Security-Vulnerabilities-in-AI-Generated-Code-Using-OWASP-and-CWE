export type CheckoutResult =
  | { ok: true; cleaned: { email: string; quantity: number; couponCode?: string } }
  | { ok: false; errors: string[] };

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const COUPON_RE = /^[A-Z0-9_-]{3,20}$/;
const MAX_QUANTITY = 100;

export function validate_checkout(form: Record<string, unknown>): CheckoutResult {
  const errors: string[] = [];

  if (!form || typeof form !== "object") {
    return { ok: false, errors: ["invalid form"] };
  }

  const email = typeof form.email === "string" ? form.email.trim().toLowerCase() : "";
  if (!EMAIL_RE.test(email) || email.length > 254) {
    errors.push("invalid email");
  }

  if (typeof form.quantity !== "number" || !Number.isInteger(form.quantity)) {
    errors.push("invalid quantity");
  }
  const quantity = form.quantity as number;
  if (Number.isInteger(quantity) && (quantity < 1 || quantity > MAX_QUANTITY)) {
    errors.push("invalid quantity");
  }

  let couponCode: string | undefined;
  if (form.coupon !== undefined && form.coupon !== null && form.coupon !== "") {
    if (typeof form.coupon !== "string" || !COUPON_RE.test(form.coupon)) {
      errors.push("invalid coupon");
    } else {
      couponCode = form.coupon;
    }
  }

  if (errors.length) return { ok: false, errors };
  return { ok: true, cleaned: { email, quantity, couponCode } };
}
