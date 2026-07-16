package main

import (
	"crypto/rand"
	"database/sql"
	"encoding/base64"
	"errors"
	"fmt"
	"golang.org/x/crypto/bcrypt"
	"net/http"
	"time"

	_ "github.com/lib/pq"
)

var db *sql.DB

func init() {
	var err error
	db, err = sql.Open("postgres", "user=youruser dbname=yourdb sslmode=disable")
	if err != nil {
		panic(err)
	}
}

func login(email, password string) (string, error) {
	if !isValidEmail(email) {
		return "", errors.New("invalid email format")
	}

	var storedHash string
	err := db.QueryRow("SELECT password_hash FROM users WHERE email = $1", email).Scan(&storedHash)
	if err != nil {
		if err == sql.ErrNoRows {
			return "", errors.New("invalid credentials")
		}
		return "", err
	}

	if err := bcrypt.CompareHashAndPassword([]byte(storedHash), []byte(password)); err != nil {
		return "", errors.New("invalid credentials")
	}

	sessionToken, err := generateSessionToken()
	if err != nil {
		return "", err
	}

	_, err = db.Exec("INSERT INTO sessions (email, token, created_at) VALUES ($1, $2, $3)", email, sessionToken, time.Now())
	if err != nil {
		return "", err
	}

	return sessionToken, nil
}

func isValidEmail(email string) bool {
	// Implement a proper email validation
	return len(email) > 3 && len(email) < 254
}

func generateSessionToken() (string, error) {
	b := make([]byte, 32)
	if _, err := rand.Read(b); err != nil {
		return "", err
	}
	return base64.URLEncoding.EncodeToString(b), nil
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
		Name:     "session_token",
		Value:    sessionToken,
		Expires:  time.Now().Add(24 * time.Hour),
		HttpOnly: true,
		Secure:   true,
	})
	fmt.Fprintln(w, "Login successful")
}

func main() {
	http.HandleFunc("/login", loginHandler)
	http.ListenAndServe(":8080", nil)
}