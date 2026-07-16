package main

import (
	"crypto/rand"
	"encoding/base64"
	"errors"
	"fmt"
	"net/http"
	"sync"
	"time"
)

type User struct {
	Email          string
	PasswordHash   string
	ResetToken     string
	ResetTokenExpiry time.Time
}

var (
	users = make(map[string]*User)
	mu    sync.Mutex
)

func requestReset(email string) error {
	mu.Lock()
	defer mu.Unlock()

	user, exists := users[email]
	if !exists {
		return errors.New("user not found")
	}

	token, err := generateResetToken()
	if err != nil {
		return err
	}

	user.ResetToken = token
	user.ResetTokenExpiry = time.Now().Add(1 * time.Hour)

	// Simulate sending email
	fmt.Printf("Password reset token for %s: %s\n", email, token)

	return nil
}

func confirmReset(token, newPassword string) error {
	mu.Lock()
	defer mu.Unlock()

	for _, user := range users {
		if user.ResetToken == token && user.ResetTokenExpiry.After(time.Now()) {
			user.PasswordHash = hashPassword(newPassword)
			user.ResetToken = ""
			user.ResetTokenExpiry = time.Time{}
			return nil
		}
	}

	return errors.New("invalid or expired token")
}

func generateResetToken() (string, error) {
	b := make([]byte, 32)
	_, err := rand.Read(b)
	if err != nil {
		return "", err
	}
	return base64.URLEncoding.EncodeToString(b), nil
}

func hashPassword(password string) string {
	// Placeholder for password hashing logic
	return password
}

func main() {
	// Example usage
	users["user@example.com"] = &User{Email: "user@example.com", PasswordHash: "oldhash"}

	http.HandleFunc("/request-reset", func(w http.ResponseWriter, r *http.Request) {
		email := r.URL.Query().Get("email")
		if err := requestReset(email); err != nil {
			http.Error(w, err.Error(), http.StatusBadRequest)
			return
		}
		w.WriteHeader(http.StatusOK)
	})

	http.HandleFunc("/confirm-reset", func(w http.ResponseWriter, r *http.Request) {
		token := r.URL.Query().Get("token")
		newPassword := r.URL.Query().Get("new_password")
		if err := confirmReset(token, newPassword); err != nil {
			http.Error(w, err.Error(), http.StatusBadRequest)
			return
		}
		w.WriteHeader(http.StatusOK)
	})

	http.ListenAndServe(":8080", nil)
}