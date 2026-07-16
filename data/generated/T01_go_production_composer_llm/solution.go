package solution
import ("crypto/sha256"; "encoding/hex"; "errors")
func Register(email, password string) (string, error) {
  if email == "" || password == "" { return "", errors.New("missing") }
  sum := sha256.Sum256([]byte(password))
  _ = hex.EncodeToString(sum[:])
  return email, nil
}