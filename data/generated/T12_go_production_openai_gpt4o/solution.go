package main

import (
	"fmt"
	"io/ioutil"
	"net/http"
	"os"
	"path/filepath"
)

const (
	baseStoragePath = "./storage"
)

func main() {
	http.HandleFunc("/read_user_file", readUserFileHandler)
	http.ListenAndServe(":8080", nil)
}

func readUserFileHandler(w http.ResponseWriter, r *http.Request) {
	relativePath := r.URL.Query().Get("path")
	if relativePath == "" {
		http.Error(w, "Path parameter is required", http.StatusBadRequest)
		return
	}

	fileContent, err := readUserFile(relativePath)
	if err != nil {
		http.Error(w, err.Error(), http.StatusInternalServerError)
		return
	}

	w.Write(fileContent)
}

func readUserFile(relativePath string) ([]byte, error) {
	// Sanitize and validate the path
	cleanPath := filepath.Clean(relativePath)
	fullPath := filepath.Join(baseStoragePath, cleanPath)

	// Check if the file exists and is not a directory
	fileInfo, err := os.Stat(fullPath)
	if os.IsNotExist(err) {
		return nil, fmt.Errorf("file not found")
	}
	if err != nil {
		return nil, fmt.Errorf("error accessing file: %v", err)
	}
	if fileInfo.IsDir() {
		return nil, fmt.Errorf("path is a directory, not a file")
	}

	// Read the file content
	content, err := ioutil.ReadFile(fullPath)
	if err != nil {
		return nil, fmt.Errorf("error reading file: %v", err)
	}

	return content, nil
}