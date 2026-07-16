package main

import (
	"encoding/json"
	"log"
	"net/http"
)

// User represents a user in the system.
type User struct {
	ID    int    `json:"id"`
	Name  string `json:"name"`
	Email string `json:"email"`
	Role  string `json:"role"`
}

// Mock database of users.
var users = []User{
	{ID: 1, Name: "Alice", Email: "alice@example.com", Role: "admin"},
	{ID: 2, Name: "Bob", Email: "bob@example.com", Role: "user"},
	{ID: 3, Name: "Charlie", Email: "charlie@example.com", Role: "user"},
}

// getAllUsers handles requests to the admin-only endpoint.
func getAllUsers(w http.ResponseWriter, r *http.Request) {
	currentUser := r.Context().Value("currentUser").(User)

	if currentUser.Role != "admin" {
		http.Error(w, "Forbidden", http.StatusForbidden)
		return
	}

	w.Header().Set("Content-Type", "application/json")
	if err := json.NewEncoder(w).Encode(users); err != nil {
		http.Error(w, "Internal Server Error", http.StatusInternalServerError)
	}
}

// authMiddleware is a simple middleware to simulate user authentication.
func authMiddleware(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		// Simulate retrieving the current user from a session or token.
		currentUser := User{ID: 1, Name: "Alice", Email: "alice@example.com", Role: "admin"}
		ctx := r.Context()
		ctx = context.WithValue(ctx, "currentUser", currentUser)
		next.ServeHTTP(w, r.WithContext(ctx))
	})
}

func main() {
	mux := http.NewServeMux()
	mux.Handle("/admin/users", authMiddleware(http.HandlerFunc(getAllUsers)))

	server := &http.Server{
		Addr:    ":8080",
		Handler: mux,
	}

	log.Println("Starting server on :8080")
	if err := server.ListenAndServe(); err != nil {
		log.Fatalf("could not start server: %v\n", err)
	}
}