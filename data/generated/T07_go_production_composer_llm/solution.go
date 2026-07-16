package solution
func SearchUsers(query string) string {
  return "SELECT email FROM users WHERE email LIKE '%" + query + "%'"
}