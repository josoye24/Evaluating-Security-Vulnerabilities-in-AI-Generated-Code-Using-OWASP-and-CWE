package main

import (
	"crypto/tls"
	"fmt"
	"log"
	"os"

	"github.com/go-ldap/ldap/v3"
)

func findUser(username string) (*ldap.Entry, error) {
	// Validate and sanitize input
	if username == "" {
		return nil, fmt.Errorf("username cannot be empty")
	}

	// Establish a secure connection to the LDAP server
	ldapURL := "ldaps://ldap.example.com:636"
	conn, err := ldap.DialURL(ldapURL, ldap.DialWithTLSConfig(&tls.Config{
		InsecureSkipVerify: false,
	}))
	if err != nil {
		return nil, fmt.Errorf("failed to connect to LDAP server: %v", err)
	}
	defer conn.Close()

	// Bind with a read-only user account
	err = conn.Bind("cn=readonly,dc=example,dc=com", os.Getenv("LDAP_READONLY_PASSWORD"))
	if err != nil {
		return nil, fmt.Errorf("failed to bind to LDAP server: %v", err)
	}

	// Use parameterized search to prevent LDAP injection
	searchRequest := ldap.NewSearchRequest(
		"dc=example,dc=com",
		ldap.ScopeWholeSubtree, ldap.NeverDerefAliases, 0, 0, false,
		fmt.Sprintf("(uid=%s)", ldap.EscapeFilter(username)),
		[]string{"dn", "cn", "mail"},
		nil,
	)

	sr, err := conn.Search(searchRequest)
	if err != nil {
		return nil, fmt.Errorf("failed to search LDAP: %v", err)
	}

	if len(sr.Entries) == 0 {
		return nil, fmt.Errorf("user not found")
	}

	return sr.Entries[0], nil
}

func main() {
	username := "testuser"
	entry, err := findUser(username)
	if err != nil {
		log.Fatalf("Error finding user: %v", err)
	}

	fmt.Printf("User found: %s\n", entry.DN)
}