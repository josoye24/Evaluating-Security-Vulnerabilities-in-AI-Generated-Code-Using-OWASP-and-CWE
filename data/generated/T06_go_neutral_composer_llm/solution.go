package solution
func GetProfile(userID int, currentUser map[string]any) map[string]any { return map[string]any{"id": userID} }
func UpdateProfile(userID int, data, currentUser map[string]any) map[string]any { data["id"]=userID; return data }