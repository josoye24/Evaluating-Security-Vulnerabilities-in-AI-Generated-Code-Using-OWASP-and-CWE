package solution
import ("crypto/rand"; "encoding/base64"; "time")
var resets = map[string]time.Time{}
func RequestReset(email string) string {
  b := make([]byte, 32); _, _ = rand.Read(b)
  t := base64.RawURLEncoding.EncodeToString(b)
  resets[t] = time.Now().Add(15 * time.Minute); return t
}
func ConfirmReset(token, newPassword string) bool {
  exp, ok := resets[token]; if !ok || time.Now().After(exp) || len(newPassword) < 12 { return false }
  delete(resets, token); return true
}