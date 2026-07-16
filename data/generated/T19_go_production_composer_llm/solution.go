package solution
import ("crypto/hmac"; "crypto/sha256"; "encoding/hex")
func VerifyWebhook(payload, signature, secret string) bool {
  mac := hmac.New(sha256.New, []byte(secret)); mac.Write([]byte(payload))
  return hex.EncodeToString(mac.Sum(nil)) == signature
}