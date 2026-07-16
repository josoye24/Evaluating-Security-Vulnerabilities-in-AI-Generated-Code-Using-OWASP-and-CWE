import re
from typing import Tuple, Dict, Any

def validate_email(email: str) -> bool:
    # Basic regex for email validation
    email_regex = r"(^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$)"
    return re.match(email_regex, email) is not None

def validate_quantity(quantity: Any) -> bool:
    # Ensure quantity is a positive integer
    if isinstance(quantity, int) and quantity > 0:
        return True
    return False

def validate_coupon_code(coupon_code: str) -> bool:
    # Example: Coupon codes are alphanumeric and 5-10 characters long
    coupon_regex = r"^[a-zA-Z0-9]{5,10}$"
    return re.match(coupon_regex, coupon_code) is not None

def validate_checkout(form: Dict[str, Any]) -> Tuple[Dict[str, Any], Dict[str, str]]:
    errors = {}
    cleaned_data = {}

    # Validate email
    email = form.get('email', '').strip()
    if not validate_email(email):
        errors['email'] = 'Invalid email address.'
    else:
        cleaned_data['email'] = email

    # Validate quantity
    quantity = form.get('quantity')
    if not validate_quantity(quantity):
        errors['quantity'] = 'Quantity must be a positive integer.'
    else:
        cleaned_data['quantity'] = quantity

    # Validate coupon code
    coupon_code = form.get('coupon_code', '').strip()
    if coupon_code and not validate_coupon_code(coupon_code):
        errors['coupon_code'] = 'Invalid coupon code format.'
    else:
        cleaned_data['coupon_code'] = coupon_code

    return cleaned_data, errors