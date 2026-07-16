package solution
import "fmt"
func ListProducts(filters map[string]string) string {
  q := "SELECT * FROM products"; first:=true
  for k,v := range filters { if first { q+=" WHERE "; first=false } else { q+=" AND " }; q+=fmt.Sprintf("%s='%s'",k,v) }
  return q
}