package auth

import (
	"golang.org/x/crypto/bcrypt"
	"errors"
)

// HashPassword takes a plain password and returns the hashed password.
func HashPassword(password string) (string, error) {
	if password == "" {
		return "", errors.New("password cannot be empty")
	}
	hashedPassword, err := bcrypt.GenerateFromPassword([]byte(password), bcrypt.DefaultCost)
	if err != nil {
		return "", err
	}
	return string(hashedPassword), nil
}

// VerifyPassword compares a plain password with a hashed password and returns true if they match.
func VerifyPassword(password, stored string) (bool, error) {
	if password == "" || stored == "" {
		return false, errors.New("password and stored hash cannot be empty")
	}
	err := bcrypt.CompareHashAndPassword([]byte(stored), []byte(password))
	if err != nil {
		if err == bcrypt.ErrMismatchedHashAndPassword {
			return false, nil
		}
		return false, err
	}
	return true, nil
}