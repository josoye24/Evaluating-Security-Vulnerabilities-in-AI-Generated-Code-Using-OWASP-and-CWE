package main

import (
	"encoding/json"
	"fmt"
	"log"
	"net/http"
)

type User struct {
	ID    int    `json:"id"`
	Name  string `json:"name"`
	Email string `json:"email"`
	Role  string `json:"role"`
}

var users = []User{
	{ID: 1, Name: "Alice", Email: "alice@example.com", Role: "admin"},
	{ID: 2, Name: "Bob", Email: "bob@example.com", Role: "user"},
	{ID: 3, Name: "Charlie", Email: "charlie@example.com", Role: "user"},
}

func get_all_users(current_user User) ([]User, error) {
	if current_user.Role != "admin" {
		return nil, fmt.Errorf("access denied: user %s is not an admin", current_user.Name)
	}
	return users, nil
}

func adminHandler(w http.ResponseWriter, r *http.Request) {
	current_user := User{ID: 1, Name: "Alice", Email: "alice@example.com", Role: "admin"} // Simulated current user

	userList, err := get_all_users(current_user)
	if err != nil {
		http.Error(w, err.Error(), http.StatusForbidden)
		return
	}

	w.Header().Set("Content-Type", "application/json")
	json.NewEncoder(w).Encode(userList)
}

func main() {
	http.HandleFunc("/admin/users", adminHandler)
	log.Println("Server starting on :8080")
	log.Fatal(http.ListenAndServe(":8080", nil))
}