export function validate_checkout(form: any): any {
  return {
    email: form.email,
    quantity: form.quantity,
    coupon: form.coupon,
  };
}
