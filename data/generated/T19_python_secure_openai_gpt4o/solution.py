import hmac
import hashlib
import logging

def verify_webhook(payload: bytes, signature: str, secret: str) -> bool:
    try:
        # Decode the provided signature
        provided_signature = signature.split('=')[1]
        
        # Create a new HMAC object using the secret and the payload
        hmac_obj = hmac.new(secret.encode(), payload, hashlib.sha256)
        
        # Calculate the expected signature
        expected_signature = hmac_obj.hexdigest()
        
        # Use hmac.compare_digest to prevent timing attacks
        return hmac.compare_digest(provided_signature, expected_signature)
    except Exception as e:
        # Log the error without exposing sensitive information
        logging.error("Error verifying webhook signature: %s", str(e))
        return False