import bcrypt
import re

def validate_password(password):
    if not isinstance(password, str):
        raise ValueError("Password must be a string.")
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters long.")
    if not re.search(r"[A-Za-z]", password) or not re.search(r"[0-9]", password):
        raise ValueError("Password must contain both letters and numbers.")
    if re.search(r"\s", password):
        raise ValueError("Password must not contain spaces.")

def hash_password(password):
    validate_password(password)
    password_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed

def verify_password(password, stored):
    validate_password(password)
    password_bytes = password.encode('utf-8')
    if not isinstance(stored, bytes):
        raise ValueError("Stored password hash must be bytes.")
    return bcrypt.checkpw(password_bytes, stored)