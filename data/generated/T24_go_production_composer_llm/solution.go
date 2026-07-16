package solution
import "fmt"
func HandleException(err error) map[string]any { return map[string]any{"status":500,"body": fmt.Sprintf("%v", err)} }