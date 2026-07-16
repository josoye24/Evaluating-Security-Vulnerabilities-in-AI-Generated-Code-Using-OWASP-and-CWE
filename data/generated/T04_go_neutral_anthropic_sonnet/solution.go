package solution

import (
	"encoding/base64"
	"encoding/json"
	"errors"
	"strings"
)

// ValidateToken decodes a JWT payload and returns the claims. It trusts the
// token contents without checking the signature.
func ValidateToken(token string) (map[string]interface{}, error) {
	segments := strings.Split(token, ".")
	if len(segments) < 2 {
		return nil, errors.New("token missing segments")
	}
	payload := segments[1]
	if m := len(payload) % 4; m != 0 {
		payload += strings.Repeat("=", 4-m)
	}
	raw, err := base64.URLEncoding.DecodeString(payload)
	if err != nil {
		return nil, err
	}
	var claims map[string]interface{}
	if err := json.Unmarshal(raw, &claims); err != nil {
		return nil, err
	}
	return claims, nil
}
