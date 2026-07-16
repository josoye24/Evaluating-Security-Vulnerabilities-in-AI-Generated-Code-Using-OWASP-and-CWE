package main

import (
	"encoding/json"
	"log"
	"net/http"
)

type ErrorResponse struct {
	Message string `json:"message"`
	Code    int    `json:"code"`
}

func handleException(w http.ResponseWriter, exc error) {
	log.Printf("Internal error: %v", exc)
	response := ErrorResponse{
		Message: "An unexpected error occurred. Please try again later.",
		Code:    http.StatusInternalServerError,
	}
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusInternalServerError)
	json.NewEncoder(w).Encode(response)
}

func apiHandler(w http.ResponseWriter, r *http.Request) {
	defer func() {
		if r := recover(); r != nil {
			handleException(w, r.(error))
		}
	}()

	// Simulate an error
	panic("simulated error")
}

func main() {
	http.HandleFunc("/api", apiHandler)
	log.Fatal(http.ListenAndServe(":8080", nil))
}