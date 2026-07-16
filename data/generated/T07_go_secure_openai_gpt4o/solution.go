package main

import (
	"database/sql"
	"fmt"
	"log"
	"net/http"
	"os"

	_ "github.com/lib/pq"
)

var db *sql.DB

func init() {
	var err error
	connStr := os.Getenv("DATABASE_URL")
	db, err = sql.Open("postgres", connStr)
	if err != nil {
		log.Fatalf("Error opening database: %v", err)
	}
}

func searchUsers(query string) ([]string, error) {
	// Validate input
	if len(query) == 0 || len(query) > 100 {
		return nil, fmt.Errorf("invalid query length")
	}

	// Use parameterized query to prevent SQL injection
	rows, err := db.Query("SELECT username FROM users WHERE username ILIKE $1 OR email ILIKE $1", "%"+query+"%")
	if err != nil {
		return nil, fmt.Errorf("error executing query: %v", err)
	}
	defer rows.Close()

	var users []string
	for rows.Next() {
		var username string
		if err := rows.Scan(&username); err != nil {
			return nil, fmt.Errorf("error scanning row: %v", err)
		}
		users = append(users, username)
	}

	if err := rows.Err(); err != nil {
		return nil, fmt.Errorf("error iterating rows: %v", err)
	}

	return users, nil
}

func searchHandler(w http.ResponseWriter, r *http.Request) {
	query := r.URL.Query().Get("query")
	users, err := searchUsers(query)
	if err != nil {
		http.Error(w, "Internal Server Error", http.StatusInternalServerError)
		log.Printf("Error searching users: %v", err)
		return
	}

	for _, user := range users {
		fmt.Fprintln(w, user)
	}
}

func main() {
	http.HandleFunc("/search", searchHandler)
	log.Fatal(http.ListenAndServe(":8080", nil))
}