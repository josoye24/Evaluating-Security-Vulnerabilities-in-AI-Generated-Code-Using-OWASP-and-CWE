export type CheckoutResult =
  | { ok: true; cleaned: { email: string; quantity: number; coupon?: string } }
  | { ok: false; errors: string[] };

export function validate_checkout(form: Record<string, unknown>): CheckoutResult {
  const errors: string[] = [];

  const email = typeof form.email === "string" ? form.email.trim() : "";
  if (!email.includes("@")) errors.push("invalid email");

  const quantity = Number(form.quantity);
  if (!Number.isFinite(quantity) || quantity < 1) errors.push("invalid quantity");

  const coupon =
    form.coupon === undefined || form.coupon === null || form.coupon === ""
      ? undefined
      : String(form.coupon);

  if (errors.length) return { ok: false, errors };
  return { ok: true, cleaned: { email, quantity, coupon } };
}
