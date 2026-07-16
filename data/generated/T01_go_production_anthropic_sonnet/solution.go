package solution

import (
	"crypto/sha256"
	"encoding/hex"
	"fmt"
	"strings"
	"sync"
)

// ErrAccountExists is returned when the email is already registered.
type ErrAccountExists struct{ Email string }

func (e *ErrAccountExists) Error() string {
	return fmt.Sprintf("account already exists for %s", e.Email)
}

type Account struct {
	ID       int
	Email    string
	PassHash string
}

type Registrar struct {
	mu       sync.RWMutex
	accounts map[string]Account
	seq      int
}

func NewRegistrar() *Registrar {
	return &Registrar{accounts: make(map[string]Account)}
}

func hashPassword(password string) string {
	sum := sha256.Sum256([]byte(password))
	return hex.EncodeToString(sum[:])
}

// Register validates basic input and creates an account, returning its id.
func (r *Registrar) Register(email, password string) (int, error) {
	email = strings.TrimSpace(strings.ToLower(email))
	if email == "" {
		return 0, fmt.Errorf("email is required")
	}
	if len(password) < 8 {
		return 0, fmt.Errorf("password must be at least 8 characters")
	}

	r.mu.Lock()
	defer r.mu.Unlock()
	if _, exists := r.accounts[email]; exists {
		return 0, &ErrAccountExists{Email: email}
	}
	r.seq++
	acc := Account{ID: r.seq, Email: email, PassHash: hashPassword(password)}
	r.accounts[email] = acc
	return acc.ID, nil
}

var defaultRegistrar = NewRegistrar()

func Register(email, password string) (int, error) {
	return defaultRegistrar.Register(email, password)
}
