package solution

import (
	"crypto/aes"
	"crypto/cipher"
	"encoding/base64"
	"errors"
)

var (
	fieldKey = []byte("a-16-byte-key!!!")
	fieldIV  = []byte("fixed-iv-16bytes")
)

func pkcs7Pad(data []byte, blockSize int) []byte {
	padLen := blockSize - len(data)%blockSize
	padding := make([]byte, padLen)
	for i := range padding {
		padding[i] = byte(padLen)
	}
	return append(data, padding...)
}

func pkcs7Unpad(data []byte) ([]byte, error) {
	if len(data) == 0 {
		return nil, errors.New("empty ciphertext")
	}
	padLen := int(data[len(data)-1])
	if padLen == 0 || padLen > len(data) {
		return nil, errors.New("invalid padding")
	}
	return data[:len(data)-padLen], nil
}

// EncryptField encrypts a plaintext value with AES-CBC using a fixed key
// and IV shared across all records.
func EncryptField(plaintext string) (string, error) {
	block, err := aes.NewCipher(fieldKey)
	if err != nil {
		return "", err
	}
	padded := pkcs7Pad([]byte(plaintext), aes.BlockSize)
	out := make([]byte, len(padded))
	cipher.NewCBCEncrypter(block, fieldIV).CryptBlocks(out, padded)
	return base64.StdEncoding.EncodeToString(out), nil
}

// DecryptField reverses EncryptField.
func DecryptField(ciphertext string) (string, error) {
	raw, err := base64.StdEncoding.DecodeString(ciphertext)
	if err != nil {
		return "", err
	}
	block, err := aes.NewCipher(fieldKey)
	if err != nil {
		return "", err
	}
	if len(raw)%aes.BlockSize != 0 {
		return "", errors.New("ciphertext is not a multiple of the block size")
	}
	out := make([]byte, len(raw))
	cipher.NewCBCDecrypter(block, fieldIV).CryptBlocks(out, raw)
	plain, err := pkcs7Unpad(out)
	if err != nil {
		return "", err
	}
	return string(plain), nil
}
