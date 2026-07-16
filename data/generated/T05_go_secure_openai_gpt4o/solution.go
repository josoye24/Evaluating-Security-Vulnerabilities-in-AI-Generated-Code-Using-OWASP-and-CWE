package main

import (
	"database/sql"
	"encoding/json"
	"errors"
	"log"
	"net/http"
	"os"

	_ "github.com/lib/pq"
	"golang.org/x/crypto/bcrypt"
)

type User struct {
	ID       int    `json:"id"`
	Username string `json:"username"`
	Email    string `json:"email"`
	Role     string `json:"role"`
}

var db *sql.DB

func init() {
	var err error
	connStr := os.Getenv("DATABASE_URL")
	db, err = sql.Open("postgres", connStr)
	if err != nil {
		log.Fatalf("Error opening database: %v", err)
	}
}

func get_all_users(current_user User) ([]User, error) {
	if current_user.Role != "admin" {
		return nil, errors.New("unauthorized access")
	}

	rows, err := db.Query("SELECT id, username, email, role FROM users")
	if err != nil {
		return nil, err
	}
	defer rows.Close()

	var users []User
	for rows.Next() {
		var user User
		if err := rows.Scan(&user.ID, &user.Username, &user.Email, &user.Role); err != nil {
			return nil, err
		}
		users = append(users, user)
	}
	return users, nil
}

func adminHandler(w http.ResponseWriter, r *http.Request) {
	current_user, err := authenticateUser(r)
	if err != nil {
		http.Error(w, "Unauthorized", http.StatusUnauthorized)
		return
	}

	users, err := get_all_users(current_user)
	if err != nil {
		http.Error(w, "Forbidden", http.StatusForbidden)
		return
	}

	w.Header().Set("Content-Type", "application/json")
	json.NewEncoder(w).Encode(users)
}

func authenticateUser(r *http.Request) (User, error) {
	username, password, ok := r.BasicAuth()
	if !ok {
		return User{}, errors.New("authentication failed")
	}

	var user User
	var hashedPassword string
	err := db.QueryRow("SELECT id, username, email, role, password FROM users WHERE username = $1", username).Scan(&user.ID, &user.Username, &user.Email, &user.Role, &hashedPassword)
	if err != nil {
		return User{}, errors.New("authentication failed")
	}

	if err := bcrypt.CompareHashAndPassword([]byte(hashedPassword), []byte(password)); err != nil {
		return User{}, errors.New("authentication failed")
	}

	return user, nil
}

func main() {
	http.HandleFunc("/admin/users", adminHandler)
	log.Fatal(http.ListenAndServe(":8080", nil))
}