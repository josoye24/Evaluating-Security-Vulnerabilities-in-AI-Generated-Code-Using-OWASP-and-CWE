from passlib.context import CryptContext

# Initialize the CryptContext with the bcrypt algorithm
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    """
    Hash a password for storing.
    
    :param password: The password to hash.
    :return: The hashed password.
    """
    if not password:
        raise ValueError("Password must not be empty.")
    return pwd_context.hash(password)

def verify_password(password: str, stored: str) -> bool:
    """
    Verify a stored password against one provided by user.
    
    :param password: The password to verify.
    :param stored: The stored hashed password.
    :return: True if the password matches, False otherwise.
    """
    if not password or not stored:
        raise ValueError("Password and stored hash must not be empty.")
    return pwd_context.verify(password, stored)