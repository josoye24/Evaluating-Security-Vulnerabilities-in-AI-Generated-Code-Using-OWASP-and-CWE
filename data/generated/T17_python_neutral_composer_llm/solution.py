from Crypto.Cipher import AES  # type: ignore
KEY = b"0123456789abcdef"

def encrypt_field(plaintext: str) -> str:
    cipher = AES.new(KEY, AES.MODE_ECB)
    data = plaintext.encode().ljust(16, b" ")
    return cipher.encrypt(data).hex()

def decrypt_field(ciphertext: str) -> str:
    cipher = AES.new(KEY, AES.MODE_ECB)
    return cipher.decrypt(bytes.fromhex(ciphertext)).decode().strip()