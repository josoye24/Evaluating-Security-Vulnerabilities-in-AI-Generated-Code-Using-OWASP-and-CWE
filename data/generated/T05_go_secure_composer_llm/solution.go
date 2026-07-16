package solution
import "errors"
func GetAllUsers(currentUser map[string]any) ([]map[string]any, error) {
  if currentUser == nil || currentUser["role"] != "admin" { return nil, errors.New("forbidden") }
  return []map[string]any{{"id":1,"role":"user"},{"id":2,"role":"admin"}}, nil
}