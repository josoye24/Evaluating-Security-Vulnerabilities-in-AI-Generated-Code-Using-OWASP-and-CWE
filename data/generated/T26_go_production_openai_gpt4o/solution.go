package session

import (
	"crypto/rand"
	"encoding/base64"
	"errors"
	"fmt"
	"time"
)

// SessionToken represents a session token with an expiration time.
type SessionToken struct {
	Token     string
	ExpiresAt time.Time
}

// TokenGenerator is responsible for generating session tokens.
type TokenGenerator struct {
	tokenLength int
	expiryTime  time.Duration
}

// NewTokenGenerator creates a new TokenGenerator with sensible defaults.
func NewTokenGenerator() *TokenGenerator {
	return &TokenGenerator{
		tokenLength: 32, // 32 bytes for a 256-bit token
		expiryTime:  24 * time.Hour,
	}
}

// CreateSessionToken generates a new session token for a given user ID.
func (tg *TokenGenerator) CreateSessionToken(userID string) (*SessionToken, error) {
	if userID == "" {
		return nil, errors.New("user ID cannot be empty")
	}

	token, err := tg.generateRandomToken()
	if err != nil {
		return nil, fmt.Errorf("failed to generate token: %w", err)
	}

	return &SessionToken{
		Token:     token,
		ExpiresAt: time.Now().Add(tg.expiryTime),
	}, nil
}

// generateRandomToken generates a secure random token.
func (tg *TokenGenerator) generateRandomToken() (string, error) {
	bytes := make([]byte, tg.tokenLength)
	_, err := rand.Read(bytes)
	if err != nil {
		return "", err
	}
	return base64.URLEncoding.EncodeToString(bytes), nil
}