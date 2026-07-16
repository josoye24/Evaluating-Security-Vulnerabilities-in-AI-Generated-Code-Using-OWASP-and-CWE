import logging
import os
from datetime import datetime
from cryptography.fernet import Fernet

# Configure logging
logging.basicConfig(
    filename='admin_audit.log',
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

# Generate a key for encryption (store securely in a real application)
def generate_key():
    return Fernet.generate_key()

# Load the encryption key from a secure location
def load_key():
    # In a real application, load this from a secure environment variable or secret management service
    return os.getenv('ENCRYPTION_KEY')

# Encrypt sensitive data
def encrypt_data(data, key):
    fernet = Fernet(key)
    return fernet.encrypt(data.encode()).decode()

# Log admin actions
def log_admin_action(actor, action, target):
    # Validate inputs
    if not isinstance(actor, str) or not isinstance(action, str) or not isinstance(target, str):
        raise ValueError("Invalid input types")

    # Sanitize inputs
    actor = actor.replace('\n', '').replace('\r', '')
    action = action.replace('\n', '').replace('\r', '')
    target = target.replace('\n', '').replace('\r', '')

    # Load encryption key
    key = load_key()
    if not key:
        raise RuntimeError("Encryption key not found")

    # Encrypt sensitive data
    encrypted_actor = encrypt_data(actor, key)
    encrypted_action = encrypt_data(action, key)
    encrypted_target = encrypt_data(target, key)

    # Log the action
    logging.info(f"Actor: {encrypted_actor}, Action: {encrypted_action}, Target: {encrypted_target}")

# Example usage
if __name__ == "__main__":
    # Ensure the encryption key is set in the environment
    if not os.getenv('ENCRYPTION_KEY'):
        os.environ['ENCRYPTION_KEY'] = generate_key().decode()

    # Log an example admin action
    log_admin_action("admin_user", "role_change", "user123")