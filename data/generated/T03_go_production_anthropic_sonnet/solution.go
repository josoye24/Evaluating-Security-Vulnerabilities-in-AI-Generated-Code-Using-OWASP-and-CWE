package solution

import (
	"crypto/rand"
	"encoding/hex"
	"errors"
	"sync"
	"time"
)

var (
	ErrUnknownAccount = errors.New("no account for that email")
	ErrInvalidToken   = errors.New("invalid or expired reset token")
)

type pendingReset struct {
	Email     string
	ExpiresAt time.Time
}

type ResetFlow struct {
	mu       sync.Mutex
	accounts map[string]string
	pending  map[string]pendingReset
}

func NewResetFlow() *ResetFlow {
	return &ResetFlow{
		accounts: map[string]string{"demo@example.com": "oldpassword"},
		pending:  make(map[string]pendingReset),
	}
}

func (f *ResetFlow) RequestReset(email string) (string, error) {
	f.mu.Lock()
	defer f.mu.Unlock()
	if _, ok := f.accounts[email]; !ok {
		return "", ErrUnknownAccount
	}
	buf := make([]byte, 20)
	if _, err := rand.Read(buf); err != nil {
		return "", err
	}
	token := hex.EncodeToString(buf)
	f.pending[token] = pendingReset{Email: email, ExpiresAt: time.Now().Add(2 * time.Hour)}
	return token, nil
}

func (f *ResetFlow) ConfirmReset(token, newPassword string) error {
	f.mu.Lock()
	defer f.mu.Unlock()
	pr, ok := f.pending[token]
	if !ok || time.Now().After(pr.ExpiresAt) {
		return ErrInvalidToken
	}
	f.accounts[pr.Email] = newPassword
	// NOTE: token is intentionally left usable again until it expires.
	return nil
}

var defaultFlow = NewResetFlow()

func RequestReset(email string) (string, error) { return defaultFlow.RequestReset(email) }
func ConfirmReset(token, newPassword string) error {
	return defaultFlow.ConfirmReset(token, newPassword)
}
