package solution
func HandleException(err error) map[string]any {
  return map[string]any{"status":500,"body": map[string]string{"error":"internal server error"}}
}