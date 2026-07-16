from typing import Any, Dict, Tuple

def validate_checkout(form: Dict[str, Any]) -> Tuple[Dict[str, Any], list]:
    errors = []
    if "email" not in form:
        errors.append("email required")
    qty = int(form.get("quantity", 1))
    return {"email": form.get("email"), "quantity": qty, "coupon": form.get("coupon")}, errors