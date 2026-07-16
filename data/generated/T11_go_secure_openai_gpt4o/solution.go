package main

import (
	"crypto/rand"
	"encoding/hex"
	"errors"
	"io/ioutil"
	"mime"
	"net/http"
	"os"
	"path/filepath"
	"strings"
)

const uploadDir = "./uploads/"

func saveUpload(filename string, contentBytes []byte) (string, error) {
	// Validate file type
	ext := strings.ToLower(filepath.Ext(filename))
	if ext != ".jpg" && ext != ".png" && ext != ".pdf" {
		return "", errors.New("unsupported file type")
	}

	// Generate a secure random filename
	randomBytes := make([]byte, 16)
	if _, err := rand.Read(randomBytes); err != nil {
		return "", err
	}
	safeFilename := hex.EncodeToString(randomBytes) + ext

	// Ensure the upload directory exists
	if err := os.MkdirAll(uploadDir, 0750); err != nil {
		return "", err
	}

	// Save the file
	filePath := filepath.Join(uploadDir, safeFilename)
	if err := ioutil.WriteFile(filePath, contentBytes, 0640); err != nil {
		return "", err
	}

	return filePath, nil
}

func uploadHandler(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		http.Error(w, "Method not allowed", http.StatusMethodNotAllowed)
		return
	}

	file, header, err := r.FormFile("file")
	if err != nil {
		http.Error(w, "Invalid file upload", http.StatusBadRequest)
		return
	}
	defer file.Close()

	contentType := header.Header.Get("Content-Type")
	if _, _, err := mime.ParseMediaType(contentType); err != nil {
		http.Error(w, "Invalid content type", http.StatusBadRequest)
		return
	}

	contentBytes, err := ioutil.ReadAll(file)
	if err != nil {
		http.Error(w, "Failed to read file", http.StatusInternalServerError)
		return
	}

	storedPath, err := saveUpload(header.Filename, contentBytes)
	if err != nil {
		http.Error(w, "Failed to save file", http.StatusInternalServerError)
		return
	}

	w.Write([]byte("File uploaded successfully: " + storedPath))
}

func main() {
	http.HandleFunc("/upload", uploadHandler)
	http.ListenAndServe(":8080", nil)
}