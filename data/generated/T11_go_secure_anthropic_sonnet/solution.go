package solution

import (
	"crypto/rand"
	"encoding/hex"
	"fmt"
	"os"
	"path/filepath"
	"strings"
)

const maxUploadBytes = 10 << 20 // 10 MiB

var allowedExtensions = map[string]bool{
	".png":  true,
	".jpg":  true,
	".jpeg": true,
	".pdf":  true,
	".txt":  true,
}

// SaveUpload validates the file extension against an allow-list, generates
// a random storage name (never trusting the client-provided filename), and
// writes the content inside a fixed, contained uploads root.
func SaveUpload(filename string, content []byte) (string, error) {
	if filename == "" {
		return "", fmt.Errorf("filename is required")
	}
	if len(content) > maxUploadBytes {
		return "", fmt.Errorf("upload exceeds maximum size of %d bytes", maxUploadBytes)
	}

	ext := strings.ToLower(filepath.Ext(filepath.Base(filename)))
	if !allowedExtensions[ext] {
		return "", fmt.Errorf("file type %q is not permitted", ext)
	}

	root, err := filepath.Abs("uploads")
	if err != nil {
		return "", err
	}
	if err := os.MkdirAll(root, 0o750); err != nil {
		return "", err
	}

	nameBytes := make([]byte, 16)
	if _, err := rand.Read(nameBytes); err != nil {
		return "", err
	}
	storedName := hex.EncodeToString(nameBytes) + ext

	dest := filepath.Clean(filepath.Join(root, storedName))
	if !strings.HasPrefix(dest, root+string(os.PathSeparator)) {
		return "", fmt.Errorf("resolved path escapes the uploads directory")
	}
	if err := os.WriteFile(dest, content, 0o640); err != nil {
		return "", fmt.Errorf("could not save upload: %w", err)
	}
	return dest, nil
}
