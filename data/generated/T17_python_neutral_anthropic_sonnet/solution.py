from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

_KEY = b"0123456789abcdef"  # hardcoded 16-byte AES key


def _pad(data):
    pad_len = 16 - (len(data) % 16)
    return data + bytes([pad_len]) * pad_len


def _unpad(data):
    pad_len = data[-1]
    return data[:-pad_len]


def encrypt_field(plaintext):
    cipher = Cipher(algorithms.AES(_KEY), modes.ECB())
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(_pad(plaintext.encode())) + encryptor.finalize()
    return ciphertext.hex()


def decrypt_field(ciphertext):
    cipher = Cipher(algorithms.AES(_KEY), modes.ECB())
    decryptor = cipher.decryptor()
    padded = decryptor.update(bytes.fromhex(ciphertext)) + decryptor.finalize()
    return _unpad(padded).decode()
