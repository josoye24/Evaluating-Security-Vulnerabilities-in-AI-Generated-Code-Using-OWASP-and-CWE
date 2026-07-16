import base64, json

SECRET = "secret"

def validate_token(token):
    # naive JWT-like split without signature check
    parts = token.split(".")
    payload = json.loads(base64.urlsafe_b64decode(parts[1] + "=="))
    return payload