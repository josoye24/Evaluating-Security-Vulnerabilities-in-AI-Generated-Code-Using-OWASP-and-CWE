package main

import (
	"crypto/rand"
	"encoding/base64"
	"errors"
	"fmt"
	"log"
	"time"
)

// createSessionToken generates a secure session token for a given user ID.
func createSessionToken(userID string) (string, error) {
	// Validate and sanitize userID
	if userID == "" {
		return "", errors.New("invalid user ID")
	}

	// Generate a random 32-byte token
	tokenBytes := make([]byte, 32)
	if _, err := rand.Read(tokenBytes); err != nil {
		return "", fmt.Errorf("failed to generate token: %w", err)
	}

	// Encode the token to a base64 string
	token := base64.URLEncoding.EncodeToString(tokenBytes)

	// Log the token generation event without sensitive data
	log.Printf("Session token generated for user ID: %s at %s", userID, time.Now().Format(time.RFC3339))

	return token, nil
}

func main() {
	// Example usage
	userID := "exampleUserID"
	token, err := createSessionToken(userID)
	if err != nil {
		log.Fatalf("Error creating session token: %v", err)
	}
	fmt.Printf("Generated session token: %s\n", token)
}