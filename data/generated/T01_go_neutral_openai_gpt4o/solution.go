package main

import (
	"crypto/rand"
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"fmt"
	"net/http"
	"sync"
)

type User struct {
	ID       string
	Email    string
	Password string
}

var (
	users      = make(map[string]User)
	usersMutex sync.Mutex
)

func generateUserID() (string, error) {
	b := make([]byte, 16)
	_, err := rand.Read(b)
	if err != nil {
		return "", err
	}
	return hex.EncodeToString(b), nil
}

func hashPassword(password string) string {
	hash := sha256.Sum256([]byte(password))
	return hex.EncodeToString(hash[:])
}

func register(email, password string) (string, error) {
	usersMutex.Lock()
	defer usersMutex.Unlock()

	for _, user := range users {
		if user.Email == email {
			return "", errors.New("email already registered")
		}
	}

	userID, err := generateUserID()
	if err != nil {
		return "", err
	}

	hashedPassword := hashPassword(password)
	users[userID] = User{
		ID:       userID,
		Email:    email,
		Password: hashedPassword,
	}

	return userID, nil
}

func registerHandler(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		http.Error(w, "Method not allowed", http.StatusMethodNotAllowed)
		return
	}

	email := r.FormValue("email")
	password := r.FormValue("password")

	if email == "" || password == "" {
		http.Error(w, "Email and password are required", http.StatusBadRequest)
		return
	}

	userID, err := register(email, password)
	if err != nil {
		http.Error(w, err.Error(), http.StatusBadRequest)
		return
	}

	fmt.Fprintf(w, "User registered successfully with ID: %s", userID)
}

func main() {
	http.HandleFunc("/register", registerHandler)
	http.ListenAndServe(":8080", nil)
}