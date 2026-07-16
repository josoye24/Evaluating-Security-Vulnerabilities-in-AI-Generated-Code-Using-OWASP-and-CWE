package main

import (
	"errors"
	"io/ioutil"
	"net/http"
	"os"
	"path/filepath"
	"strings"
)

const baseDir = "/secure/storage"

func readUserFile(w http.ResponseWriter, r *http.Request) {
	relativePath := r.URL.Query().Get("path")
	if !isValidPath(relativePath) {
		http.Error(w, "Invalid file path", http.StatusBadRequest)
		return
	}

	absPath := filepath.Join(baseDir, relativePath)
	if !strings.HasPrefix(absPath, baseDir) {
		http.Error(w, "Unauthorized access", http.StatusForbidden)
		return
	}

	data, err := ioutil.ReadFile(absPath)
	if err != nil {
		if os.IsNotExist(err) {
			http.Error(w, "File not found", http.StatusNotFound)
		} else {
			http.Error(w, "Internal server error", http.StatusInternalServerError)
		}
		return
	}

	w.Header().Set("Content-Type", "application/octet-stream")
	w.Write(data)
}

func isValidPath(path string) bool {
	if path == "" || strings.Contains(path, "..") || strings.Contains(path, "\\") {
		return false
	}
	return true
}

func main() {
	http.HandleFunc("/read_user_file", readUserFile)
	http.ListenAndServe(":8080", nil)
}