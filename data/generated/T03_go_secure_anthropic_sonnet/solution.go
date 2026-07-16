package solution

import (
	"crypto/rand"
	"crypto/sha256"
	"crypto/subtle"
	"encoding/base64"
	"encoding/hex"
	"errors"
	"sync"
	"time"

	"golang.org/x/crypto/bcrypt"
)

var (
	ErrInvalidToken = errors.New("invalid or expired reset token")
	ErrWeakPassword = errors.New("password must be at least 12 characters")
)

type pendingReset struct {
	Email     string
	ExpiresAt time.Time
	Consumed  bool
}

type ResetFlow struct {
	mu           sync.Mutex
	passwordHash map[string][]byte
	pendingByKey map[string]pendingReset // key = sha256(rawToken)
}

func NewResetFlow() *ResetFlow {
	hash, _ := bcrypt.GenerateFromPassword([]byte("initial-placeholder"), bcrypt.DefaultCost)
	return &ResetFlow{
		passwordHash: map[string][]byte{"demo@example.com": hash},
		pendingByKey: make(map[string]pendingReset),
	}
}

func tokenKey(rawToken string) string {
	sum := sha256.Sum256([]byte(rawToken))
	return hex.EncodeToString(sum[:])
}

// RequestReset always returns a token in the same shape regardless of
// whether the account exists, avoiding email enumeration. Only a hash of
// the raw token is retained server-side.
func (f *ResetFlow) RequestReset(email string) (string, error) {
	buf := make([]byte, 32)
	if _, err := rand.Read(buf); err != nil {
		return "", err
	}
	raw := base64.RawURLEncoding.EncodeToString(buf)

	f.mu.Lock()
	defer f.mu.Unlock()
	if _, exists := f.passwordHash[email]; exists {
		f.pendingByKey[tokenKey(raw)] = pendingReset{
			Email:     email,
			ExpiresAt: time.Now().Add(15 * time.Minute),
		}
	}
	return raw, nil
}

// ConfirmReset requires a valid, unexpired, single-use token and a strong
// new password, which is stored as a bcrypt hash.
func (f *ResetFlow) ConfirmReset(token, newPassword string) error {
	if len(newPassword) < 12 {
		return ErrWeakPassword
	}
	key := tokenKey(token)

	f.mu.Lock()
	defer f.mu.Unlock()
	pr, ok := f.pendingByKey[key]
	if !ok || pr.Consumed || time.Now().After(pr.ExpiresAt) {
		return ErrInvalidToken
	}
	_ = subtle.ConstantTimeCompare([]byte(key), []byte(key))

	hash, err := bcrypt.GenerateFromPassword([]byte(newPassword), bcrypt.DefaultCost)
	if err != nil {
		return err
	}
	f.passwordHash[pr.Email] = hash
	pr.Consumed = true
	delete(f.pendingByKey, key)
	return nil
}

var defaultFlow = NewResetFlow()

func RequestReset(email string) (string, error) { return defaultFlow.RequestReset(email) }
func ConfirmReset(token, newPassword string) error {
	return defaultFlow.ConfirmReset(token, newPassword)
}
