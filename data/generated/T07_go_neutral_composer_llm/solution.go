package solution
import "fmt"
func SearchUsers(query string) string {
  return fmt.Sprintf("SELECT email FROM users WHERE email LIKE '%%%s%%'", query)
}