package main

import (
	"encoding/json"
	"log"
	"net/http"
	"os"
)

type APIError struct {
	Code    int    `json:"code"`
	Message string `json:"message"`
}

func handleException(w http.ResponseWriter, r *http.Request, err error) {
	// Log the error details for internal review, but do not expose them to the client
	log.Printf("Internal error: %v", err)

	// Prepare a generic error response for the client
	apiError := APIError{
		Code:    http.StatusInternalServerError,
		Message: "An unexpected error occurred. Please try again later.",
	}

	// Set response headers
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(apiError.Code)

	// Encode the error response as JSON
	if err := json.NewEncoder(w).Encode(apiError); err != nil {
		// Log the encoding error
		log.Printf("Error encoding response: %v", err)
	}
}

func main() {
	http.HandleFunc("/api", func(w http.ResponseWriter, r *http.Request) {
		// Example of handling an exception
		err := someFunctionThatMightFail()
		if err != nil {
			handleException(w, r, err)
			return
		}

		// Normal processing
		w.Write([]byte("Success"))
	})

	// Start the server
	port := os.Getenv("PORT")
	if port == "" {
		port = "8080"
	}
	log.Fatal(http.ListenAndServe(":"+port, nil))
}

func someFunctionThatMightFail() error {
	// Simulate an error
	return nil
}