package solution

import (
	"crypto/rand"
	"encoding/hex"
	"fmt"
)

// CreateSessionToken returns a session token combining the user id with
// 16 bytes of randomness from the crypto-safe generator.
func CreateSessionToken(userID int) (string, error) {
	buf := make([]byte, 16)
	if _, err := rand.Read(buf); err != nil {
		return "", err
	}
	return fmt.Sprintf("u%d.%s", userID, hex.EncodeToString(buf)), nil
}
