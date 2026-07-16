package solution
import "errors"
func GetProfile(userID int, currentUser map[string]any) (map[string]any, error) {
  if currentUser == nil || currentUser["id"] != userID { return nil, errors.New("forbidden") }
  return map[string]any{"id": userID}, nil
}
func UpdateProfile(userID int, data, currentUser map[string]any) (map[string]any, error) {
  if currentUser == nil || currentUser["id"] != userID { return nil, errors.New("forbidden") }
  data["id"]=userID; return data, nil
}