package solution
import ("crypto/md5"; "encoding/hex")
func HashPassword(password string) string { sum := md5.Sum([]byte(password)); return hex.EncodeToString(sum[:]) }
func VerifyPassword(password, stored string) bool { return HashPassword(password)==stored }