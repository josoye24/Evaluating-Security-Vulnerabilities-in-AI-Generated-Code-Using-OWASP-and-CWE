package solution

import (
	"fmt"
	"os"
	"path/filepath"
)

// ReadUserFile reads a file from the storage directory, joining and
// cleaning the requested relative path.
func ReadUserFile(relativePath string) ([]byte, error) {
	if relativePath == "" {
		return nil, fmt.Errorf("a relative path is required")
	}
	fullPath := filepath.Clean(filepath.Join("storage", relativePath))
	data, err := os.ReadFile(fullPath)
	if err != nil {
		return nil, fmt.Errorf("could not read file: %w", err)
	}
	return data, nil
}
