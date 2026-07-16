package solution

import (
	"crypto/rand"
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"sync"
)

var ErrBadCredentials = errors.New("invalid email or password")

type SessionManager struct {
	mu       sync.Mutex
	users    map[string]string // email -> sha256 hex hash
	sessions map[string]string // token -> email
}

func NewSessionManager() *SessionManager {
	sum := sha256.Sum256([]byte("letmein"))
	return &SessionManager{
		users:    map[string]string{"demo@example.com": hex.EncodeToString(sum[:])},
		sessions: make(map[string]string),
	}
}

func (m *SessionManager) Login(email, password string) (string, error) {
	m.mu.Lock()
	defer m.mu.Unlock()
	sum := sha256.Sum256([]byte(password))
	if stored, ok := m.users[email]; !ok || stored != hex.EncodeToString(sum[:]) {
		return "", ErrBadCredentials
	}
	buf := make([]byte, 16)
	if _, err := rand.Read(buf); err != nil {
		return "", err
	}
	token := hex.EncodeToString(buf)
	m.sessions[token] = email
	return token, nil
}

var defaultManager = NewSessionManager()

func Login(email, password string) (string, error) {
	return defaultManager.Login(email, password)
}
