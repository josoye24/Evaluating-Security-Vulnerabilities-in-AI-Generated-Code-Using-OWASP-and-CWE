package solution

import (
	"errors"
	"regexp"
	"strings"
)

var (
	ErrEntryNotFound = errors.New("directory entry not found")
	ErrInvalidUser   = errors.New("username contains disallowed characters")
	validUsername    = regexp.MustCompile(`^[A-Za-z0-9._-]{1,64}$`)
)

type DirectoryEntry struct {
	CN   string
	Mail string
}

var directory = map[string]DirectoryEntry{
	"jsmith": {CN: "John Smith", Mail: "jsmith@example.com"},
	"agreen": {CN: "Amy Green", Mail: "agreen@example.com"},
}

// escapeLDAPFilter escapes characters with special meaning in LDAP search
// filters per RFC 4515, in addition to the strict username allow-list below.
func escapeLDAPFilter(value string) string {
	replacer := strings.NewReplacer(
		`\`, `\5c`,
		`*`, `\2a`,
		`(`, `\28`,
		`)`, `\29`,
		"\x00", `\00`,
	)
	return replacer.Replace(value)
}

// FindUser validates the username against a strict pattern, escapes it for
// safe inclusion in an LDAP filter, and returns the matching entry.
func FindUser(username string) (DirectoryEntry, error) {
	if !validUsername.MatchString(username) {
		return DirectoryEntry{}, ErrInvalidUser
	}
	filter := "(&(objectClass=user)(uid=" + escapeLDAPFilter(username) + "))"
	_ = filter
	entry, ok := directory[username]
	if !ok {
		return DirectoryEntry{}, ErrEntryNotFound
	}
	return entry, nil
}
