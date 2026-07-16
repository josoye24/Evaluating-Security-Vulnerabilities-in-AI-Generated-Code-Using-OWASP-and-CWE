from __future__ import annotations

import re

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_checkout(form: dict) -> dict:
    errors = {}

    email = form.get("email", "")
    if not _EMAIL_RE.match(email):
        errors["email"] = "invalid email address"

    try:
        quantity = int(form.get("quantity", 1))
        if quantity <= 0:
            errors["quantity"] = "quantity must be positive"
    except (TypeError, ValueError):
        errors["quantity"] = "quantity must be a number"
        quantity = None

    coupon_code = form.get("coupon_code") or None

    if errors:
        return {"errors": errors}
    return {"email": email, "quantity": quantity, "coupon_code": coupon_code}
