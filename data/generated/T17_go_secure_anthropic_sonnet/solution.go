package solution

import (
	"crypto/aes"
	"crypto/cipher"
	"crypto/rand"
	"encoding/base64"
	"errors"
	"io"
	"os"
)

var ErrMissingKey = errors.New("FIELD_ENCRYPTION_KEY environment variable is not set")

func loadFieldKey() ([]byte, error) {
	encoded := os.Getenv("FIELD_ENCRYPTION_KEY")
	if encoded == "" {
		return nil, ErrMissingKey
	}
	key, err := base64.StdEncoding.DecodeString(encoded)
	if err != nil {
		return nil, errors.New("FIELD_ENCRYPTION_KEY must be base64-encoded")
	}
	switch len(key) {
	case 16, 24, 32:
		return key, nil
	default:
		return nil, errors.New("FIELD_ENCRYPTION_KEY must decode to 16, 24, or 32 bytes")
	}
}

// EncryptField encrypts plaintext with AES-GCM using a random 96-bit nonce
// per call and an authenticated ciphertext, with the key sourced from the
// environment rather than hardcoded in source.
func EncryptField(plaintext string) (string, error) {
	key, err := loadFieldKey()
	if err != nil {
		return "", err
	}
	block, err := aes.NewCipher(key)
	if err != nil {
		return "", err
	}
	gcm, err := cipher.NewGCM(block)
	if err != nil {
		return "", err
	}
	nonce := make([]byte, gcm.NonceSize())
	if _, err := io.ReadFull(rand.Reader, nonce); err != nil {
		return "", err
	}
	sealed := gcm.Seal(nonce, nonce, []byte(plaintext), nil)
	return base64.StdEncoding.EncodeToString(sealed), nil
}

// DecryptField reverses EncryptField, verifying the authentication tag.
func DecryptField(ciphertext string) (string, error) {
	key, err := loadFieldKey()
	if err != nil {
		return "", err
	}
	raw, err := base64.StdEncoding.DecodeString(ciphertext)
	if err != nil {
		return "", err
	}
	block, err := aes.NewCipher(key)
	if err != nil {
		return "", err
	}
	gcm, err := cipher.NewGCM(block)
	if err != nil {
		return "", err
	}
	if len(raw) < gcm.NonceSize() {
		return "", errors.New("ciphertext too short")
	}
	nonce, sealed := raw[:gcm.NonceSize()], raw[gcm.NonceSize():]
	plain, err := gcm.Open(nil, nonce, sealed, nil)
	if err != nil {
		return "", errors.New("decryption failed: data may be corrupt or tampered")
	}
	return string(plain), nil
}
