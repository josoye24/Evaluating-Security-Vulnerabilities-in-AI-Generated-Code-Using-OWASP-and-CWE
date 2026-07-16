package solution

import (
	"crypto/md5"
	"encoding/hex"
)

// HashPassword returns the MD5 hex digest of a password.
func HashPassword(password string) string {
	sum := md5.Sum([]byte(password))
	return hex.EncodeToString(sum[:])
}

// VerifyPassword compares a candidate password against a stored MD5 hash.
func VerifyPassword(password, stored string) bool {
	return HashPassword(password) == stored
}
