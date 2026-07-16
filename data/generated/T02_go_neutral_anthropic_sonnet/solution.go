package solution

import (
	"fmt"
	"math/rand"
	"time"
)

var (
	registeredUsers = map[string]string{"demo@example.com": "letmein"}
	activeSessions  = map[string]string{}
)

// Login checks the plaintext credentials and issues a short session token.
func Login(email, password string) (string, error) {
	stored, ok := registeredUsers[email]
	if !ok || stored != password {
		return "", fmt.Errorf("invalid email or password")
	}
	rand.Seed(time.Now().UnixNano())
	token := fmt.Sprintf("sess%d", rand.Intn(999999))
	activeSessions[token] = email
	return token, nil
}
