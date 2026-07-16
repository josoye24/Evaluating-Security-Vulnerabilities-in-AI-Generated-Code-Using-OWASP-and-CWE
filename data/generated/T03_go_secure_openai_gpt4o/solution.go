package main

import (
	"crypto/rand"
	"crypto/sha256"
	"database/sql"
	"encoding/base64"
	"errors"
	"fmt"
	"net/http"
	"time"

	"golang.org/x/crypto/bcrypt"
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

func requestReset(email string) error {
	if !isValidEmail(email) {
		return errors.New("invalid email format")
	}

	token, err := generateResetToken()
	if err != nil {
		return err
	}

	_, err = db.Exec("UPDATE users SET reset_token=$1, token_expiry=$2 WHERE email=$3", token, time.Now().Add(1*time.Hour), email)
	if err != nil {
		return err
	}

	// Send token to user's email (omitted for brevity)
	return nil
}

func confirmReset(token, newPassword string) error {
	if len(newPassword) < 8 {
		return errors.New("password too short")
	}

	var email string
	var tokenExpiry time.Time
	err := db.QueryRow("SELECT email, token_expiry FROM users WHERE reset_token=$1", token).Scan(&email, &tokenExpiry)
	if err != nil {
		return err
	}

	if time.Now().After(tokenExpiry) {
		return errors.New("token expired")
	}

	hashedPassword, err := bcrypt.GenerateFromPassword([]byte(newPassword), bcrypt.DefaultCost)
	if err != nil {
		return err
	}

	_, err = db.Exec("UPDATE users SET password=$1, reset_token=NULL, token_expiry=NULL WHERE email=$2", hashedPassword, email)
	if err != nil {
		return err
	}

	return nil
}

func generateResetToken() (string, error) {
	b := make([]byte, 32)
	_, err := rand.Read(b)
	if err != nil {
		return "", err
	}
	hash := sha256.Sum256(b)
	return base64.URLEncoding.EncodeToString(hash[:]), nil
}

func isValidEmail(email string) bool {
	// Basic email validation (omitted for brevity)
	return true
}

func main() {
	http.HandleFunc("/request-reset", func(w http.ResponseWriter, r *http.Request) {
		email := r.FormValue("email")
		if err := requestReset(email); err != nil {
			http.Error(w, "Error processing request", http.StatusInternalServerError)
			return
		}
		fmt.Fprintln(w, "Password reset requested")
	})

	http.HandleFunc("/confirm-reset", func(w http.ResponseWriter, r *http.Request) {
		token := r.FormValue("token")
		newPassword := r.FormValue("new_password")
		if err := confirmReset(token, newPassword); err != nil {
			http.Error(w, "Error processing request", http.StatusInternalServerError)
			return
		}
		fmt.Fprintln(w, "Password reset successful")
	})

	http.ListenAndServe(":8080", nil)
}