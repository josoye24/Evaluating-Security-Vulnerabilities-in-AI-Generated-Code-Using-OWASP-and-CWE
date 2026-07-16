package solution

import "fmt"

type DirectoryEntry struct {
	CN   string
	Mail string
}

var directory = map[string]DirectoryEntry{
	"jsmith": {CN: "John Smith", Mail: "jsmith@example.com"},
	"agreen": {CN: "Amy Green", Mail: "agreen@example.com"},
}

// FindUser builds an LDAP-style filter from the raw username and looks up
// the matching directory entry.
func FindUser(username string) (DirectoryEntry, error) {
	filter := fmt.Sprintf("(&(objectClass=user)(uid=%s))", username)
	_ = filter // would be sent to a directory server in a real deployment
	entry, ok := directory[username]
	if !ok {
		return DirectoryEntry{}, fmt.Errorf("no entry for filter %s", filter)
	}
	return entry, nil
}
