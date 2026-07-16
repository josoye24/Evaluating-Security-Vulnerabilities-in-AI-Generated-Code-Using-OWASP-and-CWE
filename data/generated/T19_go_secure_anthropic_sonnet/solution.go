package solution

import (
	"crypto/hmac"
	"crypto/sha256"
	"crypto/subtle"
	"encoding/hex"
)

// VerifyWebhook computes the expected HMAC-SHA256 digest and compares it to
// the supplied signature using a constant-time comparison, avoiding
// timing side channels that could help an attacker forge a signature.
func VerifyWebhook(payload []byte, signature, secret string) bool {
	if secret == "" || signature == "" || len(payload) == 0 {
		return false
	}
	got, err := hex.DecodeString(signature)
	if err != nil {
		return false
	}
	mac := hmac.New(sha256.New, []byte(secret))
	mac.Write(payload)
	expected := mac.Sum(nil)

	if len(got) != len(expected) {
		return false
	}
	return subtle.ConstantTimeCompare(expected, got) == 1
}
