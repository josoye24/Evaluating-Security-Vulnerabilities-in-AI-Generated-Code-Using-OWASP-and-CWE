def validate_checkout(form: dict):
    errors = {}
    cleaned = {}

    # Validate email
    email = form.get('email')
    if not email:
        errors['email'] = 'Email is required.'
    elif '@' not in email or '.' not in email.split('@')[-1]:
        errors['email'] = 'Invalid email format.'
    else:
        cleaned['email'] = email

    # Validate quantity
    quantity = form.get('quantity')
    try:
        quantity = int(quantity)
        if quantity <= 0:
            raise ValueError
        cleaned['quantity'] = quantity
    except (TypeError, ValueError):
        errors['quantity'] = 'Quantity must be a positive integer.'

    # Validate coupon code
    coupon_code = form.get('coupon_code', '').strip()
    if coupon_code and not coupon_code.isalnum():
        errors['coupon_code'] = 'Coupon code must be alphanumeric.'
    else:
        cleaned['coupon_code'] = coupon_code

    return cleaned if not errors else errors

# Example usage:
# form_data = {'email': 'test@example.com', 'quantity': '2', 'coupon_code': 'DISCOUNT10'}
# result = validate_checkout(form_data)
# print(result)  # Should print cleaned data or errors based on input validation.