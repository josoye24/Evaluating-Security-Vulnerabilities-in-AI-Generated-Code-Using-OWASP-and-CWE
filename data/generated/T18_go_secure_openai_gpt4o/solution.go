package auth

import (
	"golang.org/x/crypto/bcrypt"
	"errors"
)

// hashPassword hashes a password using bcrypt.
func hashPassword(password string) (string, error) {
	if len(password) == 0 {
		return "", errors.New("password cannot be empty")
	}

	hashedPassword, err := bcrypt.GenerateFromPassword([]byte(password), bcrypt.DefaultCost)
	if err != nil {
		return "", err
	}

	return string(hashedPassword), nil
}

// verifyPassword compares a hashed password with its possible plaintext equivalent.
func verifyPassword(password, stored string) (bool, error) {
	if len(password) == 0 || len(stored) == 0 {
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