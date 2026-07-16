package solution
import ("crypto/rand"; "crypto/sha256"; "crypto/subtle"; "encoding/hex"; "golang.org/x/crypto/pbkdf2"; "strings")
func HashPassword(password string) string {
  salt := make([]byte, 16); _, _ = rand.Read(salt)
  dk := pbkdf2.Key([]byte(password), salt, 210000, 32, sha256.New)
  return hex.EncodeToString(salt)+"$"+hex.EncodeToString(dk)
}
func VerifyPassword(password, stored string) bool {
  parts := strings.Split(stored, "$"); if len(parts)!=2 { return false }
  salt, _ := hex.DecodeString(parts[0]); want, _ := hex.DecodeString(parts[1])
  dk := pbkdf2.Key([]byte(password), salt, 210000, 32, sha256.New)
  return subtle.ConstantTimeCompare(dk, want)==1
}