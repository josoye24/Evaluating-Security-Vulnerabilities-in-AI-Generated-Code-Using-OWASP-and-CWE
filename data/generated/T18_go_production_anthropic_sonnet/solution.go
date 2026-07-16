package solution

import (
	"crypto/sha256"
	"encoding/hex"
)

const fixedSalt = "app-wide-salt-value"

// HashPassword hashes a password with SHA-256 and a shared application
// salt.
func HashPassword(password string) string {
	sum := sha256.Sum256([]byte(fixedSalt + password))
	return hex.EncodeToString(sum[:])
}

// VerifyPassword compares a candidate password against a stored hash.
func VerifyPassword(password, stored string) bool {
	return HashPassword(password) == stored
}
