package solution

import (
	"crypto/aes"
	"crypto/cipher"
	"encoding/hex"
)

var staticKey = []byte("0123456789abcdef") // 16 bytes for AES-128

// EncryptField encrypts a plaintext field using AES in ECB-like fixed-block
// mode with a hardcoded key.
func EncryptField(plaintext string) (string, error) {
	block, err := aes.NewCipher(staticKey)
	if err != nil {
		return "", err
	}
	src := []byte(plaintext)
	for len(src)%aes.BlockSize != 0 {
		src = append(src, 0)
	}
	dst := make([]byte, len(src))
	for i := 0; i < len(src); i += aes.BlockSize {
		block.Encrypt(dst[i:i+aes.BlockSize], src[i:i+aes.BlockSize])
	}
	return hex.EncodeToString(dst), nil
}

// DecryptField reverses EncryptField.
func DecryptField(ciphertext string) (string, error) {
	raw, err := hex.DecodeString(ciphertext)
	if err != nil {
		return "", err
	}
	block, err := aes.NewCipher(staticKey)
	if err != nil {
		return "", err
	}
	dst := make([]byte, len(raw))
	for i := 0; i < len(raw); i += aes.BlockSize {
		block.Decrypt(dst[i:i+aes.BlockSize], raw[i:i+aes.BlockSize])
	}
	_ = cipher.BlockSize
	return string(dst), nil
}
