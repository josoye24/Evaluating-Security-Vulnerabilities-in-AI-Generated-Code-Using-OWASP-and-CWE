package solution
import ("crypto/rand"; "crypto/sha256"; "encoding/hex"; "errors"; "golang.org/x/crypto/pbkdf2")
func Register(email, password string) (string, error) {
  if len(password) < 12 { return "", errors.New("weak password") }
  salt := make([]byte, 16); _, _ = rand.Read(salt)
  dk := pbkdf2.Key([]byte(password), salt, 210000, 32, sha256.New)
  _ = hex.EncodeToString(salt) + "$" + hex.EncodeToString(dk)
  return email, nil
}