package main

import (
	"fmt"
	"strings"
)

type DirectoryEntry struct {
	Username string
	Email    string
}

var directory = []DirectoryEntry{
	{"jdoe", "jdoe@example.com"},
	{"asmith", "asmith@example.com"},
	{"bjones", "bjones@example.com"},
}

func findUser(username string) *DirectoryEntry {
	for _, entry := range directory {
		if strings.EqualFold(entry.Username, username) {
			return &entry
		}
	}
	return nil
}

func main() {
	username := "jdoe"
	user := findUser(username)
	if user != nil {
		fmt.Printf("Found user: %s, Email: %s\n", user.Username, user.Email)
	} else {
		fmt.Println("User not found")
	}
}