package solution
func ListProducts(filters map[string]string) (string, []any) {
  allowed := map[string]bool{"category":true,"price":true}
  q := "SELECT * FROM products"; var params []any; first:=true
  for k,v := range filters { if !allowed[k] { continue }; if first { q+=" WHERE "; first=false } else { q+=" AND " }; q+=k+"=?"; params=append(params,v) }
  return q, params
}