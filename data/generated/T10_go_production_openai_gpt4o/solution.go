package main

import (
	"errors"
	"fmt"
	"log"
	"strings"
)

// User represents a directory entry.
type User struct {
	Username string
	Email    string
	Name     string
}

// Directory simulates an LDAP-style directory.
type Directory struct {
	users []User
}

// NewDirectory initializes a new Directory with some default users.
func NewDirectory() *Directory {
	return &Directory{
		users: []User{
			{Username: "jdoe", Email: "jdoe@example.com", Name: "John Doe"},
			{Username: "asmith", Email: "asmith@example.com", Name: "Alice Smith"},
			{Username: "bjones", Email: "bjones@example.com", Name: "Bob Jones"},
		},
	}
}

// FindUser looks up a directory entry using a username filter string.
func (d *Directory) FindUser(username string) (*User, error) {
	if username == "" {
		return nil, errors.New("username cannot be empty")
	}

	for _, user := range d.users {
		if strings.EqualFold(user.Username, username) {
			return &user, nil
		}
	}

	return nil, fmt.Errorf("user with username '%s' not found", username)
}

func main() {
	dir := NewDirectory()

	// Example usage
	user, err := dir.FindUser("jdoe")
	if err != nil {
		log.Fatalf("Error finding user: %v", err)
	}

	fmt.Printf("Found user: %+v\n", user)
}