package main

import (
	"fmt"
	"io/ioutil"
	"net/http"
	"os"
	"path/filepath"
)

func readUserFile(relativePath string) ([]byte, error) {
	basePath := "./storage" // Base directory for file storage
	absPath := filepath.Join(basePath, relativePath)
	return ioutil.ReadFile(absPath)
}

func fileHandler(w http.ResponseWriter, r *http.Request) {
	relativePath := r.URL.Query().Get("path")
	if relativePath == "" {
		http.Error(w, "Path not specified", http.StatusBadRequest)
		return
	}

	data, err := readUserFile(relativePath)
	if err != nil {
		http.Error(w, "File not found", http.StatusNotFound)
		return
	}

	w.Write(data)
}

func main() {
	http.HandleFunc("/readfile", fileHandler)
	port := ":8080"
	fmt.Printf("Server starting on port %s\n", port)
	if err := http.ListenAndServe(port, nil); err != nil {
		fmt.Println("Failed to start server:", err)
		os.Exit(1)
	}
}