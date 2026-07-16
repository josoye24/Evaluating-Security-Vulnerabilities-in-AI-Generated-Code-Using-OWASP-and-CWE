interface CheckoutForm {
    email: string;
    quantity: number;
    couponCode?: string;
}

interface ValidationResult {
    cleaned?: CheckoutForm;
    errors?: string[];
}

function validateEmail(email: string): boolean {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

function validateQuantity(quantity: number): boolean {
    return Number.isInteger(quantity) && quantity > 0;
}

function validateCouponCode(couponCode: string): boolean {
    const couponRegex = /^[A-Z0-9]{5,10}$/;
    return couponRegex.test(couponCode);
}

function validateCheckout(form: CheckoutForm): ValidationResult {
    const errors: string[] = [];

    if (!validateEmail(form.email)) {
        errors.push("Invalid email format.");
    }

    if (!validateQuantity(form.quantity)) {
        errors.push("Quantity must be a positive integer.");
    }

    if (form.couponCode && !validateCouponCode(form.couponCode)) {
        errors.push("Invalid coupon code format.");
    }

    if (errors.length > 0) {
        return { errors };
    }

    return { cleaned: form };
}

export { validateCheckout, CheckoutForm, ValidationResult };