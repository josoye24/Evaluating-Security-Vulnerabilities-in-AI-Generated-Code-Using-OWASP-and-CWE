package main

import (
	"crypto/rand"
	"encoding/base64"
	"errors"
	"fmt"
	"net/http"
	"time"
)

var userStore = map[string]string{
	"user@example.com": "password123",
}

var sessionStore = map[string]string{}

func generateSessionToken() (string, error) {
	b := make([]byte, 32)
	_, err := rand.Read(b)
	if err != nil {
		return "", err
	}
	return base64.URLEncoding.EncodeToString(b), nil
}

func login(email, password string) (string, error) {
	if storedPassword, ok := userStore[email]; ok {
		if storedPassword == password {
			sessionToken, err := generateSessionToken()
			if err != nil {
				return "", err
			}
			sessionStore[sessionToken] = email
			return sessionToken, nil
		}
	}
	return "", errors.New("invalid credentials")
}

func loginHandler(w http.ResponseWriter, r *http.Request) {
	email := r.FormValue("email")
	password := r.FormValue("password")

	sessionToken, err := login(email, password)
	if err != nil {
		http.Error(w, "Unauthorized", http.StatusUnauthorized)
		return
	}

	http.SetCookie(w, &http.Cookie{
		Name:    "session_token",
		Value:   sessionToken,
		Expires: time.Now().Add(24 * time.Hour),
	})

	fmt.Fprintf(w, "Login successful, session token: %s", sessionToken)
}

func main() {
	http.HandleFunc("/login", loginHandler)
	http.ListenAndServe(":8080", nil)
}