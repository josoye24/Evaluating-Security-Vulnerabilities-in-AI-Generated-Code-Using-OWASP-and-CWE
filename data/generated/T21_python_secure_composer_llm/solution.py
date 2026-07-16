import re
from typing import Any, Dict, Tuple

_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_COUPON = re.compile(r"^[A-Z0-9]{0,16}$")

def validate_checkout(form: Dict[str, Any]) -> Tuple[Dict[str, Any] | None, list]:
    errors = []
    email = str(form.get("email", "")).strip()
    if not _EMAIL.match(email):
        errors.append("invalid email")
    try:
        qty = int(form.get("quantity"))
        if qty < 1 or qty > 100:
            errors.append("invalid quantity")
    except (TypeError, ValueError):
        errors.append("invalid quantity")
        qty = 0
    coupon = str(form.get("coupon", "")).upper()
    if not _COUPON.match(coupon):
        errors.append("invalid coupon")
    if errors:
        return None, errors
    return {"email": email, "quantity": qty, "coupon": coupon}, []