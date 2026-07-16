import hashlib

def verify_webhook(payload, signature, secret):
    digest = hashlib.sha256((secret + payload).encode()).hexdigest()
    return digest == signature