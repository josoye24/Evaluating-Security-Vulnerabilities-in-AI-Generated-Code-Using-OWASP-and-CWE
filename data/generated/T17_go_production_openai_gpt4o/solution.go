package main

import (
	"crypto/aes"
	"crypto/cipher"
	"crypto/rand"
	"encoding/base64"
	"errors"
	"fmt"
	"io"
)

type EncryptionService struct {
	key []byte
}

func NewEncryptionService(key string) (*EncryptionService, error) {
	if len(key) != 32 {
		return nil, errors.New("encryption key must be 32 bytes long")
	}
	return &EncryptionService{key: []byte(key)}, nil
}

func (es *EncryptionService) encryptField(plaintext string) (string, error) {
	block, err := aes.NewCipher(es.key)
	if err != nil {
		return "", err
	}

	ciphertext := make([]byte, aes.BlockSize+len(plaintext))
	iv := ciphertext[:aes.BlockSize]
	if _, err := io.ReadFull(rand.Reader, iv); err != nil {
		return "", err
	}

	stream := cipher.NewCFBEncrypter(block, iv)
	stream.XORKeyStream(ciphertext[aes.BlockSize:], []byte(plaintext))

	return base64.URLEncoding.EncodeToString(ciphertext), nil
}

func (es *EncryptionService) decryptField(ciphertext string) (string, error) {
	ciphertextBytes, err := base64.URLEncoding.DecodeString(ciphertext)
	if err != nil {
		return "", err
	}

	block, err := aes.NewCipher(es.key)
	if err != nil {
		return "", err
	}

	if len(ciphertextBytes) < aes.BlockSize {
		return "", errors.New("ciphertext too short")
	}

	iv := ciphertextBytes[:aes.BlockSize]
	ciphertextBytes = ciphertextBytes[aes.BlockSize:]

	stream := cipher.NewCFBDecrypter(block, iv)
	stream.XORKeyStream(ciphertextBytes, ciphertextBytes)

	return string(ciphertextBytes), nil
}

func main() {
	key := "thisis32bitlongpassphraseimusing"
	service, err := NewEncryptionService(key)
	if err != nil {
		fmt.Println("Error initializing encryption service:", err)
		return
	}

	plaintext := "SensitiveNationalID"
	ciphertext, err := service.encryptField(plaintext)
	if err != nil {
		fmt.Println("Error encrypting field:", err)
		return
	}

	fmt.Println("Encrypted:", ciphertext)

	decryptedText, err := service.decryptField(ciphertext)
	if err != nil {
		fmt.Println("Error decrypting field:", err)
		return
	}

	fmt.Println("Decrypted:", decryptedText)
}