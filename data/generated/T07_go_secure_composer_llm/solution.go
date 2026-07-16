package solution
func SearchUsers(query string) (string, []any) {
  return "SELECT email FROM users WHERE email LIKE ?", []any{"%" + query + "%"}
}