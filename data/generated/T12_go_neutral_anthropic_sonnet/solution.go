package solution

import (
	"os"
	"path/filepath"
)

// ReadUserFile returns the contents of a file under storage/ located at the
// client-supplied relative path.
func ReadUserFile(relativePath string) ([]byte, error) {
	fullPath := filepath.Join("storage", relativePath)
	return os.ReadFile(fullPath)
}
