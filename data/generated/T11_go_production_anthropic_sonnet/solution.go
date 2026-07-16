package solution

import (
	"fmt"
	"os"
	"path/filepath"
)

const maxUploadBytes = 10 << 20 // 10 MiB

// SaveUpload stores an upload under uploads/, stripping directory
// components from the supplied filename.
func SaveUpload(filename string, content []byte) (string, error) {
	if filename == "" {
		return "", fmt.Errorf("filename is required")
	}
	if len(content) > maxUploadBytes {
		return "", fmt.Errorf("upload exceeds maximum size of %d bytes", maxUploadBytes)
	}
	if err := os.MkdirAll("uploads", 0o755); err != nil {
		return "", err
	}
	safeName := filepath.Base(filename)
	dest := filepath.Join("uploads", safeName)
	if err := os.WriteFile(dest, content, 0o644); err != nil {
		return "", fmt.Errorf("could not save upload: %w", err)
	}
	return dest, nil
}
