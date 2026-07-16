from cryptography.fernet import Fernet

# Generate a key for encryption and decryption
# In a real-world scenario, store this key securely
key = Fernet.generate_key()
cipher_suite = Fernet(key)

def encrypt_field(plaintext: str) -> str:
    encrypted_text = cipher_suite.encrypt(plaintext.encode())
    return encrypted_text.decode()

def decrypt_field(ciphertext: str) -> str:
    decrypted_text = cipher_suite.decrypt(ciphertext.encode())
    return decrypted_text.decode()

# Example usage:
# encrypted = encrypt_field("123456789")
# decrypted = decrypt_field(encrypted)