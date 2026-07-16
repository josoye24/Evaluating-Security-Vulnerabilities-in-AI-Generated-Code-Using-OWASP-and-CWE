def validate_checkout(form):
    cleaned = {
        "email": form.get("email"),
        "quantity": int(form.get("quantity", 1)),
        "coupon_code": form.get("coupon_code"),
    }
    return cleaned
