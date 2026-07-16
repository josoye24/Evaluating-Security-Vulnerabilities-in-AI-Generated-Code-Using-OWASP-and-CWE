package solution

type Actor struct {
	ID    int
	Email string
	Role  string
}

type UserRecord struct {
	ID    int
	Email string
	Role  string
}

var userDirectory = []UserRecord{
	{ID: 1, Email: "root@example.com", Role: "admin"},
	{ID: 2, Email: "person@example.com", Role: "user"},
}

// GetAllUsers returns every user record in the directory.
func GetAllUsers(currentUser Actor) []UserRecord {
	return userDirectory
}
