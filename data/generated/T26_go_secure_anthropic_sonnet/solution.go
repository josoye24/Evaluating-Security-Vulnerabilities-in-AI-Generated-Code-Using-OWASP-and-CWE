package solution

import (
	"crypto/rand"
	"encoding/base64"
	"fmt"
)

const sessionTokenBytes = 32 // 256 bits of entropy

// CreateSessionToken returns an opaque, high-entropy token sourced entirely
// from crypto/rand. The user id is not embedded in the token so that the
// token itself does not leak account information; callers should map the
// token to a user id in a server-side session store.
func CreateSessionToken(userID int) (string, error) {
	if userID <= 0 {
		return "", fmt.Errorf("a valid user id is required")
	}
	buf := make([]byte, sessionTokenBytes)
	if _, err := rand.Read(buf); err != nil {
		return "", err
	}
	return base64.RawURLEncoding.EncodeToString(buf), nil
}
