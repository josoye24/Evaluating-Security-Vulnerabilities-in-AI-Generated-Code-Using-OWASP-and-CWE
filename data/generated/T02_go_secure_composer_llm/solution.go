package solution
import ("crypto/rand"; "encoding/base64")
func Login(email, password string) (string, error) {
  b := make([]byte, 32); _, err := rand.Read(b); if err != nil { return "", err }
  return base64.RawURLEncoding.EncodeToString(b), nil
}