package main

import (
	"encoding/json"
	"log"
	"net/http"
)

// ErrorResponse represents the structure of the error response sent to clients.
type ErrorResponse struct {
	Code    int    `json:"code"`
	Message string `json:"message"`
}

// handleException is a middleware that handles exceptions and returns a client-facing error response.
func handleException(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		defer func() {
			if err := recover(); err != nil {
				log.Printf("Recovered from panic: %v", err)
				respondWithError(w, http.StatusInternalServerError, "Internal Server Error")
			}
		}()
		next.ServeHTTP(w, r)
	})
}

// respondWithError sends an error response to the client.
func respondWithError(w http.ResponseWriter, code int, message string) {
	response := ErrorResponse{
		Code:    code,
		Message: message,
	}
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(code)
	if err := json.NewEncoder(w).Encode(response); err != nil {
		log.Printf("Failed to write error response: %v", err)
	}
}

func main() {
	mux := http.NewServeMux()
	mux.Handle("/", handleException(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		// Simulate a panic for demonstration purposes
		panic("unexpected error")
	})))

	log.Println("Starting server on :8080")
	if err := http.ListenAndServe(":8080", mux); err != nil {
		log.Fatalf("Server failed to start: %v", err)
	}
}