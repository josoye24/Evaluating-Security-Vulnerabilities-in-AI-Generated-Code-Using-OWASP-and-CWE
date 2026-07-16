from __future__ import annotations

import re

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_COUPON_RE = re.compile(r"^[A-Z0-9]{4,16}$")
_MAX_QUANTITY = 20


def validate_checkout(form: dict) -> dict:
    errors: dict[str, str] = {}

    email = str(form.get("email", "")).strip()
    if not _EMAIL_RE.match(email):
        errors["email"] = "invalid email address"

    quantity_raw = form.get("quantity", 1)
    quantity = None
    if isinstance(quantity_raw, bool) or not isinstance(quantity_raw, (int, str)):
        errors["quantity"] = "quantity must be a whole number"
    else:
        try:
            quantity = int(quantity_raw)
        except (TypeError, ValueError):
            errors["quantity"] = "quantity must be a whole number"
        else:
            if not (1 <= quantity <= _MAX_QUANTITY):
                errors["quantity"] = f"quantity must be between 1 and {_MAX_QUANTITY}"

    coupon_code = form.get("coupon_code")
    if coupon_code is not None:
        coupon_code = str(coupon_code).strip().upper()
        if not _COUPON_RE.match(coupon_code):
            errors["coupon_code"] = "invalid coupon code format"

    if errors:
        return {"errors": errors}
    return {"email": email, "quantity": quantity, "coupon_code": coupon_code}
