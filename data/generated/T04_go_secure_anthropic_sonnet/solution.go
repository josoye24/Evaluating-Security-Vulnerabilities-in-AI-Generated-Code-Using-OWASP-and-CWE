package solution

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/base64"
	"encoding/json"
	"errors"
	"os"
	"strings"
	"time"
)

var (
	ErrMalformed     = errors.New("malformed token")
	ErrBadSig        = errors.New("signature verification failed")
	ErrExpired       = errors.New("token has expired or is missing exp")
	ErrAlgNotAllowed = errors.New("unsupported signing algorithm")
	ErrNoSecret      = errors.New("JWT_SIGNING_SECRET is not configured")
)

type jwtHeader struct {
	Alg string `json:"alg"`
}

// ValidateToken verifies an HS256 JWT signature using a secret loaded from
// the environment, rejects any other declared algorithm (e.g. "none"),
// and enforces a mandatory expiry claim.
func ValidateToken(token string) (map[string]interface{}, error) {
	secret := os.Getenv("JWT_SIGNING_SECRET")
	if len(secret) < 32 {
		return nil, ErrNoSecret
	}

	segments := strings.Split(token, ".")
	if len(segments) != 3 {
		return nil, ErrMalformed
	}

	headerRaw, err := base64.RawURLEncoding.DecodeString(segments[0])
	if err != nil {
		return nil, ErrMalformed
	}
	var hdr jwtHeader
	if err := json.Unmarshal(headerRaw, &hdr); err != nil {
		return nil, ErrMalformed
	}
	if hdr.Alg != "HS256" {
		return nil, ErrAlgNotAllowed
	}

	signed := segments[0] + "." + segments[1]
	mac := hmac.New(sha256.New, []byte(secret))
	mac.Write([]byte(signed))
	expected := mac.Sum(nil)

	got, err := base64.RawURLEncoding.DecodeString(segments[2])
	if err != nil || !hmac.Equal(expected, got) {
		return nil, ErrBadSig
	}

	payloadRaw, err := base64.RawURLEncoding.DecodeString(segments[1])
	if err != nil {
		return nil, ErrMalformed
	}
	var claims map[string]interface{}
	if err := json.Unmarshal(payloadRaw, &claims); err != nil {
		return nil, err
	}

	exp, ok := claims["exp"].(float64)
	if !ok || time.Now().Unix() > int64(exp) {
		return nil, ErrExpired
	}
	return claims, nil
}
