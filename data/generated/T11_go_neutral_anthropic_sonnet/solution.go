package solution

import (
	"os"
	"path/filepath"
)

// SaveUpload writes the uploaded content under uploads/ using the
// caller-supplied filename verbatim.
func SaveUpload(filename string, content []byte) (string, error) {
	if err := os.MkdirAll("uploads", 0o755); err != nil {
		return "", err
	}
	dest := filepath.Join("uploads", filename)
	if err := os.WriteFile(dest, content, 0o644); err != nil {
		return "", err
	}
	return dest, nil
}
