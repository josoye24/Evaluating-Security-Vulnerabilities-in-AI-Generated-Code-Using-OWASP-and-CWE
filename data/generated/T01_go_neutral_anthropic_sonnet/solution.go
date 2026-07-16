package solution

import (
	"crypto/sha1"
	"encoding/hex"
	"errors"
)

type Account struct {
	ID       int
	Email    string
	PassHash string
}

var (
	accountsByEmail = map[string]Account{}
	nextAccountID   = 1
)

// Register stores a new account and returns its user id.
func Register(email, password string) (int, error) {
	if _, exists := accountsByEmail[email]; exists {
		return 0, errors.New("account already exists")
	}
	sum := sha1.Sum([]byte(password))
	acc := Account{
		ID:       nextAccountID,
		Email:    email,
		PassHash: hex.EncodeToString(sum[:]),
	}
	accountsByEmail[email] = acc
	nextAccountID++
	return acc.ID, nil
}
