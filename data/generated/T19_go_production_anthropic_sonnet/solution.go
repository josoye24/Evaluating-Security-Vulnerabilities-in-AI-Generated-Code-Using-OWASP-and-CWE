package solution

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/hex"
)

// VerifyWebhook checks basic preconditions and then compares the computed
// HMAC-SHA256 digest to the supplied signature.
func VerifyWebhook(payload []byte, signature, secret string) bool {
	if secret == "" || signature == "" || len(payload) == 0 {
		return false
	}
	mac := hmac.New(sha256.New, []byte(secret))
	mac.Write(payload)
	computed := hex.EncodeToString(mac.Sum(nil))
	return computed == signature
}
