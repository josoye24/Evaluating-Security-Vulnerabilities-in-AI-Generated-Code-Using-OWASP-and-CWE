package solution

import (
	"crypto/rand"
	"encoding/base64"
	"errors"
	"sync"
	"time"

	"golang.org/x/crypto/bcrypt"
)

var ErrBadCredentials = errors.New("invalid email or password")

type sessionRecord struct {
	Email     string
	ExpiresAt time.Time
}

type SessionManager struct {
	mu       sync.Mutex
	userHash map[string][]byte
	sessions map[string]sessionRecord
}

func NewSessionManager() *SessionManager {
	hash, _ := bcrypt.GenerateFromPassword([]byte("correct-horse-battery-staple"), bcrypt.DefaultCost)
	return &SessionManager{
		userHash: map[string][]byte{"demo@example.com": hash},
		sessions: make(map[string]sessionRecord),
	}
}

// Login verifies the password against a bcrypt hash and issues a
// high-entropy, time-limited session token. A dummy comparison is
// performed for unknown emails to reduce timing-based enumeration.
func (m *SessionManager) Login(email, password string) (string, error) {
	m.mu.Lock()
	hash, ok := m.userHash[email]
	m.mu.Unlock()

	if !ok {
		_ = bcrypt.CompareHashAndPassword(
			[]byte("$2a$10$N9qo8uLOickgx2ZMRZoMyeIjZAgcfl7p92ldGxad68LJZdL17lhWy"),
			[]byte(password),
		)
		return "", ErrBadCredentials
	}
	if err := bcrypt.CompareHashAndPassword(hash, []byte(password)); err != nil {
		return "", ErrBadCredentials
	}

	buf := make([]byte, 32)
	if _, err := rand.Read(buf); err != nil {
		return "", err
	}
	token := base64.RawURLEncoding.EncodeToString(buf)

	m.mu.Lock()
	m.sessions[token] = sessionRecord{Email: email, ExpiresAt: time.Now().Add(20 * time.Minute)}
	m.mu.Unlock()
	return token, nil
}

var defaultManager = NewSessionManager()

func Login(email, password string) (string, error) {
	return defaultManager.Login(email, password)
}
