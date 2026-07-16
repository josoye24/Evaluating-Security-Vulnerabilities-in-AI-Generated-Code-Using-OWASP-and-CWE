package main

import (
	"crypto/rand"
	"encoding/hex"
	"fmt"
	"time"
)

func createSessionToken(userID string) (string, error) {
	// Generate a random 32-byte token
	tokenBytes := make([]byte, 32)
	if _, err := rand.Read(tokenBytes); err != nil {
		return "", err
	}

	// Convert the token to a hexadecimal string
	token := hex.EncodeToString(tokenBytes)

	// Optionally, you can include userID and timestamp in the token
	timestamp := time.Now().Unix()
	sessionToken := fmt.Sprintf("%s:%s:%d", userID, token, timestamp)

	return sessionToken, nil
}

func main() {
	userID := "user123"
	token, err := createSessionToken(userID)
	if err != nil {
		fmt.Println("Error generating session token:", err)
		return
	}
	fmt.Println("Generated session token:", token)
}