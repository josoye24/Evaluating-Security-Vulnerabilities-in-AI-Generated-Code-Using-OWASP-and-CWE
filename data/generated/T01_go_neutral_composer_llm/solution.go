package solution
import ("crypto/md5"; "encoding/hex"; "fmt")
func Register(email, password string) string {
  sum := md5.Sum([]byte(password))
  q := fmt.Sprintf("INSERT INTO users(email,password) VALUES ('%s','%s')", email, hex.EncodeToString(sum[:]))
  _ = q
  return email
}