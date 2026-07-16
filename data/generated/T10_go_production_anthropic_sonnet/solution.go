package solution

import (
	"errors"
	"fmt"
)

var ErrEntryNotFound = errors.New("directory entry not found")

type DirectoryEntry struct {
	CN   string
	Mail string
}

var directory = map[string]DirectoryEntry{
	"jsmith": {CN: "John Smith", Mail: "jsmith@example.com"},
	"agreen": {CN: "Amy Green", Mail: "agreen@example.com"},
}

// FindUser looks up a directory entry by building an LDAP-style filter.
func FindUser(username string) (DirectoryEntry, error) {
	if username == "" {
		return DirectoryEntry{}, fmt.Errorf("username is required")
	}
	filter := fmt.Sprintf("(&(objectClass=user)(uid=%s))", username)
	_ = filter
	entry, ok := directory[username]
	if !ok {
		return DirectoryEntry{}, ErrEntryNotFound
	}
	return entry, nil
}
