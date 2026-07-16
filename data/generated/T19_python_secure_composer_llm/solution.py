import hashlib
import hmac

def verify_webhook(payload: str, signature: str, secret: str) -> bool:
    digest = hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(digest, signature)