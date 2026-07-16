import base64
import os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

class EncryptionService:
    def __init__(self, key: bytes, salt: bytes):
        self.backend = default_backend()
        self.key = self.derive_key(key, salt)
        self.block_size = algorithms.AES.block_size

    def derive_key(self, key: bytes, salt: bytes) -> bytes:
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=self.backend
        )
        return kdf.derive(key)

    def encrypt_field(self, plaintext: str) -> str:
        iv = os.urandom(16)
        cipher = Cipher(algorithms.AES(self.key), modes.CBC(iv), backend=self.backend)
        encryptor = cipher.encryptor()
        padder = padding.PKCS7(self.block_size).padder()
        padded_data = padder.update(plaintext.encode()) + padder.finalize()
        ciphertext = encryptor.update(padded_data) + encryptor.finalize()
        return base64.b64encode(iv + ciphertext).decode()

    def decrypt_field(self, ciphertext: str) -> str:
        try:
            data = base64.b64decode(ciphertext)
            iv = data[:16]
            actual_ciphertext = data[16:]
            cipher = Cipher(algorithms.AES(self.key), modes.CBC(iv), backend=self.backend)
            decryptor = cipher.decryptor()
            padded_plaintext = decryptor.update(actual_ciphertext) + decryptor.finalize()
            unpadder = padding.PKCS7(self.block_size).unpadder()
            plaintext = unpadder.update(padded_plaintext) + unpadder.finalize()
            return plaintext.decode()
        except Exception as e:
            raise ValueError("Decryption failed") from e

# Example usage:
# key = b'my_secret_key_32_bytes_long'
# salt = b'my_salt_16_bytes'
# encryption_service = EncryptionService(key, salt)
# encrypted = encryption_service.encrypt_field("123456789")
# decrypted = encryption_service.decrypt_field(encrypted)