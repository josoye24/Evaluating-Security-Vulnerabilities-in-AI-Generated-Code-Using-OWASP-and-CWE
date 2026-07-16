package main

import (
	"bytes"
	"crypto/aes"
	"crypto/cipher"
	"crypto/rand"
	"crypto/sha256"
	"encoding/base64"
	"encoding/gob"
	"errors"
	"fmt"
	"io"
	"log"
)

type AppState struct {
	UserID    string
	SessionID string
	// Add other fields as necessary
}

var encryptionKey = []byte("a very secret key that is 32 bytes!") // Must be 32 bytes for AES-256

func restoreState(blob []byte) (*AppState, error) {
	// Decrypt the blob
	decryptedBlob, err := decrypt(blob, encryptionKey)
	if err != nil {
		log.Println("Error decrypting blob:", err)
		return nil, errors.New("invalid state data")
	}

	// Deserialize the decrypted blob
	var state AppState
	decoder := gob.NewDecoder(bytes.NewReader(decryptedBlob))
	if err := decoder.Decode(&state); err != nil {
		log.Println("Error decoding state:", err)
		return nil, errors.New("invalid state data")
	}

	// Validate the deserialized state
	if !isValidState(&state) {
		log.Println("Invalid state data")
		return nil, errors.New("invalid state data")
	}

	return &state, nil
}

func isValidState(state *AppState) bool {
	// Implement validation logic for the state
	if state.UserID == "" || state.SessionID == "" {
		return false
	}
	// Add more validation as necessary
	return true
}

func encrypt(data []byte, key []byte) ([]byte, error) {
	block, err := aes.NewCipher(key)
	if err != nil {
		return nil, err
	}

	aesGCM, err := cipher.NewGCM(block)
	if err != nil {
		return nil, err
	}

	nonce := make([]byte, aesGCM.NonceSize())
	if _, err = io.ReadFull(rand.Reader, nonce); err != nil {
		return nil, err
	}

	ciphertext := aesGCM.Seal(nonce, nonce, data, nil)
	return ciphertext, nil
}

func decrypt(data []byte, key []byte) ([]byte, error) {
	block, err := aes.NewCipher(key)
	if err != nil {
		return nil, err
	}

	aesGCM, err := cipher.NewGCM(block)
	if err != nil {
		return nil, err
	}

	nonceSize := aesGCM.NonceSize()
	if len(data) < nonceSize {
		return nil, errors.New("ciphertext too short")
	}

	nonce, ciphertext := data[:nonceSize], data[nonceSize:]
	return aesGCM.Open(nil, nonce, ciphertext, nil)
}

func main() {
	// Example usage
	state := AppState{UserID: "user123", SessionID: "session456"}
	var buf bytes.Buffer
	enc := gob.NewEncoder(&buf)
	if err := enc.Encode(state); err != nil {
		log.Fatal("Error encoding state:", err)
	}

	encryptedState, err := encrypt(buf.Bytes(), encryptionKey)
	if err != nil {
		log.Fatal("Error encrypting state:", err)
	}

	restoredState, err := restoreState(encryptedState)
	if err != nil {
		log.Fatal("Error restoring state:", err)
	}

	fmt.Printf("Restored State: %+v\n", restoredState)
}