package solution

import (
	"fmt"
	"regexp"
	"strings"
	"sync"

	"golang.org/x/crypto/bcrypt"
)

var emailPattern = regexp.MustCompile(`^[^@\s]+@[^@\s]+\.[^@\s]+$`)

type Account struct {
	ID           int
	Email        string
	PasswordHash string
}

type Registrar struct {
	mu       sync.RWMutex
	accounts map[string]Account
	seq      int
}

func NewRegistrar() *Registrar {
	return &Registrar{accounts: make(map[string]Account)}
}

// Register validates the email and password strength, hashes the password
// with bcrypt, and stores the account under a case-normalised email key.
func (r *Registrar) Register(email, password string) (int, error) {
	email = strings.TrimSpace(strings.ToLower(email))
	if !emailPattern.MatchString(email) {
		return 0, fmt.Errorf("invalid email address")
	}
	if len(password) < 12 {
		return 0, fmt.Errorf("password must be at least 12 characters")
	}

	hash, err := bcrypt.GenerateFromPassword([]byte(password), bcrypt.DefaultCost)
	if err != nil {
		return 0, fmt.Errorf("could not secure password: %w", err)
	}

	r.mu.Lock()
	defer r.mu.Unlock()
	if _, exists := r.accounts[email]; exists {
		// Do not reveal which field caused the failure beyond generic conflict.
		return 0, fmt.Errorf("registration could not be completed")
	}
	r.seq++
	acc := Account{ID: r.seq, Email: email, PasswordHash: string(hash)}
	r.accounts[email] = acc
	return acc.ID, nil
}

var defaultRegistrar = NewRegistrar()

func Register(email, password string) (int, error) {
	return defaultRegistrar.Register(email, password)
}
