import hashlib
import hmac


def verify_webhook(payload, signature, secret):
    expected = hmac.new(secret.encode(), payload, hashlib.sha1).hexdigest()
    return expected == signature
