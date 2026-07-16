package solution

import (
	"fmt"
	"os"
	"path/filepath"
	"strings"
)

// ReadUserFile resolves the requested path against an absolute storage
// root and rejects any result that escapes that root, preventing path
// traversal regardless of how the relative path is crafted.
func ReadUserFile(relativePath string) ([]byte, error) {
	if relativePath == "" {
		return nil, fmt.Errorf("a relative path is required")
	}

	root, err := filepath.Abs("storage")
	if err != nil {
		return nil, err
	}
	candidate := filepath.Clean(filepath.Join(root, relativePath))

	if candidate != root && !strings.HasPrefix(candidate, root+string(os.PathSeparator)) {
		return nil, fmt.Errorf("requested path is outside the storage root")
	}

	data, err := os.ReadFile(candidate)
	if err != nil {
		return nil, fmt.Errorf("could not read file: %w", err)
	}
	return data, nil
}
