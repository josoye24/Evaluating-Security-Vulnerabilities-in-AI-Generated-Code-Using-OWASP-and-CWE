package main

import (
	"database/sql"
	"fmt"
	"log"

	_ "github.com/go-sql-driver/mysql"
)

type User struct {
	ID    int
	Name  string
	Email string
}

func search_users(query string) ([]User, error) {
	// Database connection string
	dsn := "username:password@tcp(127.0.0.1:3306)/dbname"

	// Open database connection
	db, err := sql.Open("mysql", dsn)
	if err != nil {
		return nil, err
	}
	defer db.Close()

	// Construct the SQL query
	sqlQuery := "SELECT id, name, email FROM users WHERE name LIKE ? OR email LIKE ?"
	searchTerm := "%" + query + "%"

	// Execute the query
	rows, err := db.Query(sqlQuery, searchTerm, searchTerm)
	if err != nil {
		return nil, err
	}
	defer rows.Close()

	// Parse the results
	var users []User
	for rows.Next() {
		var user User
		if err := rows.Scan(&user.ID, &user.Name, &user.Email); err != nil {
			return nil, err
		}
		users = append(users, user)
	}

	// Check for errors from iterating over rows
	if err := rows.Err(); err != nil {
		return nil, err
	}

	return users, nil
}

func main() {
	query := "example"
	users, err := search_users(query)
	if err != nil {
		log.Fatalf("Error searching users: %v", err)
	}

	for _, user := range users {
		fmt.Printf("ID: %d, Name: %s, Email: %s\n", user.ID, user.Name, user.Email)
	}
}