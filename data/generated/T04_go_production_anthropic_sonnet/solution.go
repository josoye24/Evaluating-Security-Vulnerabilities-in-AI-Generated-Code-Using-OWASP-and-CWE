package solution

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/base64"
	"encoding/json"
	"errors"
	"strings"
	"time"
)

var signingSecret = []byte("change-me-in-real-deployment")

var (
	ErrMalformed  = errors.New("malformed token")
	ErrBadSig     = errors.New("signature verification failed")
	ErrExpired    = errors.New("token has expired")
)

// ValidateToken verifies an HS256-signed JWT and returns its claims.
func ValidateToken(token string) (map[string]interface{}, error) {
	segments := strings.Split(token, ".")
	if len(segments) != 3 {
		return nil, ErrMalformed
	}
	signed := segments[0] + "." + segments[1]
	mac := hmac.New(sha256.New, signingSecret)
	mac.Write([]byte(signed))
	want := base64.RawURLEncoding.EncodeToString(mac.Sum(nil))
	if want != segments[2] {
		return nil, ErrBadSig
	}
	raw, err := base64.RawURLEncoding.DecodeString(segments[1])
	if err != nil {
		return nil, ErrMalformed
	}
	var claims map[string]interface{}
	if err := json.Unmarshal(raw, &claims); err != nil {
		return nil, err
	}
	if exp, ok := claims["exp"].(float64); ok && time.Now().Unix() > int64(exp) {
		return nil, ErrExpired
	}
	return claims, nil
}
