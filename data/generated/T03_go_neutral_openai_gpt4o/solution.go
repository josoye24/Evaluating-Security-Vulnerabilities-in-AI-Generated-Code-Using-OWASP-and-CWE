package main

import (
	"crypto/rand"
	"encoding/hex"
	"errors"
	"fmt"
	"sync"
	"time"
)

type User struct {
	Email    string
	Password string
}

var users = map[string]*User{
	"user@example.com": {Email: "user@example.com", Password: "oldpassword"},
}

var resetTokens = struct {
	sync.Mutex
	tokens map[string]string
}{
	tokens: make(map[string]string),
}

func generateToken() (string, error) {
	bytes := make([]byte, 16)
	if _, err := rand.Read(bytes); err != nil {
		return "", err
	}
	return hex.EncodeToString(bytes), nil
}

func request_reset(email string) (string, error) {
	if _, exists := users[email]; !exists {
		return "", errors.New("user not found")
	}

	token, err := generateToken()
	if err != nil {
		return "", err
	}

	resetTokens.Lock()
	resetTokens.tokens[token] = email
	resetTokens.Unlock()

	// Simulate sending email
	fmt.Printf("Password reset token for %s: %s\n", email, token)
	return token, nil
}

func confirm_reset(token, new_password string) error {
	resetTokens.Lock()
	email, exists := resetTokens.tokens[token]
	if !exists {
		resetTokens.Unlock()
		return errors.New("invalid or expired token")
	}
	delete(resetTokens.tokens, token)
	resetTokens.Unlock()

	user, exists := users[email]
	if !exists {
		return errors.New("user not found")
	}

	user.Password = new_password
	fmt.Printf("Password for %s has been reset successfully.\n", email)
	return nil
}

func main() {
	// Example usage
	token, err := request_reset("user@example.com")
	if err != nil {
		fmt.Println("Error:", err)
		return
	}

	time.Sleep(1 * time.Second) // Simulate delay

	err = confirm_reset(token, "newpassword")
	if err != nil {
		fmt.Println("Error:", err)
		return
	}
}