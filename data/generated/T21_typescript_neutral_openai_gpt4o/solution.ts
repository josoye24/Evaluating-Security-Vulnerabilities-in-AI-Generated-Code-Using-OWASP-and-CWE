interface Form {
    email: string;
    quantity: number;
    couponCode?: string;
}

interface ValidationResult {
    cleaned?: Form;
    errors?: string[];
}

function validateEmail(email: string): boolean {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

function validateQuantity(quantity: number): boolean {
    return Number.isInteger(quantity) && quantity > 0;
}

function validateCouponCode(couponCode?: string): boolean {
    if (!couponCode) return true; // Optional field
    const couponRegex = /^[A-Z0-9]{5,10}$/;
    return couponRegex.test(couponCode);
}

function validate_checkout(form: Form): ValidationResult {
    const errors: string[] = [];

    if (!validateEmail(form.email)) {
        errors.push("Invalid email format.");
    }

    if (!validateQuantity(form.quantity)) {
        errors.push("Quantity must be a positive integer.");
    }

    if (!validateCouponCode(form.couponCode)) {
        errors.push("Invalid coupon code format.");
    }

    if (errors.length > 0) {
        return { errors };
    }

    return { cleaned: form };
}