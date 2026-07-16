import hmac
import hashlib

def verify_webhook(payload, signature, secret):
    secret_bytes = secret.encode('utf-8')
    payload_bytes = payload.encode('utf-8')
    expected_signature = hmac.new(secret_bytes, payload_bytes, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected_signature, signature)