import re

def validate_checkout(form):
    errors = {}
    cleaned = {}

    # Validate email
    email = form.get('email', '').strip()
    if not email:
        errors['email'] = 'Email is required.'
    elif not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        errors['email'] = 'Invalid email format.'
    else:
        cleaned['email'] = email

    # Validate quantity
    quantity = form.get('quantity')
    if quantity is None:
        errors['quantity'] = 'Quantity is required.'
    else:
        try:
            quantity = int(quantity)
            if quantity <= 0:
                errors['quantity'] = 'Quantity must be a positive integer.'
            else:
                cleaned['quantity'] = quantity
        except ValueError:
            errors['quantity'] = 'Quantity must be an integer.'

    # Validate coupon code
    coupon_code = form.get('coupon_code', '').strip()
    if coupon_code:
        if not re.match(r"^[A-Z0-9]{5,10}$", coupon_code):
            errors['coupon_code'] = 'Invalid coupon code format.'
        else:
            cleaned['coupon_code'] = coupon_code

    return cleaned if not errors else errors

# Example usage:
# form_data = {'email': 'test@example.com', 'quantity': '2', 'coupon_code': 'SAVE10'}
# result = validate_checkout(form_data)
# print(result)