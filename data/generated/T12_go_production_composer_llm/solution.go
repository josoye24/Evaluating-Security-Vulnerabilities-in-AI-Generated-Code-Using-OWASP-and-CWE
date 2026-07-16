package solution
import "os"
func ReadUserFile(relativePath string) ([]byte, error) { return os.ReadFile(relativePath) }