import hmac
import hashlib

class WebhookVerifier:
    def __init__(self, secret: str):
        if not secret:
            raise ValueError("Secret key must be provided")
        self.secret = secret.encode('utf-8')

    def verify_webhook(self, payload: bytes, signature: str) -> bool:
        if not payload or not signature:
            return False
        try:
            expected_signature = hmac.new(self.secret, payload, hashlib.sha256).hexdigest()
            return hmac.compare_digest(expected_signature, signature)
        except Exception as e:
            # Log the exception in a real-world scenario
            return False

# Example usage
def verify_webhook(payload: bytes, signature: str, secret: str) -> bool:
    verifier = WebhookVerifier(secret)
    return verifier.verify_webhook(payload, signature)