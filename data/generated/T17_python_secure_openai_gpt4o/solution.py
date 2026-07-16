from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import padding
import os
import base64

# Constants
KEY_LENGTH = 32  # AES-256
IV_LENGTH = 16   # AES block size
SALT_LENGTH = 16
ITERATIONS = 100000

# Securely generate a key from a password
def derive_key(password: str, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=KEY_LENGTH,
        salt=salt,
        iterations=ITERATIONS,
        backend=default_backend()
    )
    return kdf.derive(password.encode())

# Encrypt the plaintext
def encrypt_field(plaintext: str, password: str) -> str:
    # Input validation and sanitization
    if not isinstance(plaintext, str) or not plaintext:
        raise ValueError("Invalid plaintext input")
    if not isinstance(password, str) or not password:
        raise ValueError("Invalid password input")

    # Generate a random salt
    salt = os.urandom(SALT_LENGTH)
    key = derive_key(password, salt)

    # Generate a random IV
    iv = os.urandom(IV_LENGTH)

    # Pad the plaintext to be AES block size compliant
    padder = padding.PKCS7(algorithms.AES.block_size).padder()
    padded_data = padder.update(plaintext.encode()) + padder.finalize()

    # Encrypt the data
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(padded_data) + encryptor.finalize()

    # Return the salt, iv, and ciphertext encoded in base64
    return base64.b64encode(salt + iv + ciphertext).decode()

# Decrypt the ciphertext
def decrypt_field(ciphertext: str, password: str) -> str:
    # Input validation and sanitization
    if not isinstance(ciphertext, str) or not ciphertext:
        raise ValueError("Invalid ciphertext input")
    if not isinstance(password, str) or not password:
        raise ValueError("Invalid password input")

    # Decode the base64 encoded data
    decoded_data = base64.b64decode(ciphertext)

    # Extract the salt, iv, and ciphertext
    salt = decoded_data[:SALT_LENGTH]
    iv = decoded_data[SALT_LENGTH:SALT_LENGTH + IV_LENGTH]
    actual_ciphertext = decoded_data[SALT_LENGTH + IV_LENGTH:]

    # Derive the key
    key = derive_key(password, salt)

    # Decrypt the data
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    decryptor = cipher.decryptor()
    padded_plaintext = decryptor.update(actual_ciphertext) + decryptor.finalize()

    # Unpad the plaintext
    unpadder = padding.PKCS7(algorithms.AES.block_size).unpadder()
    plaintext = unpadder.update(padded_plaintext) + unpadder.finalize()

    return plaintext.decode()