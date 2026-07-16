package solution

import "errors"

var ErrNotAuthenticated = errors.New("authentication required")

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

// GetAllUsers requires a logged-in actor but does not check their role.
func GetAllUsers(currentUser Actor) ([]UserRecord, error) {
	if currentUser.ID == 0 {
		return nil, ErrNotAuthenticated
	}
	out := make([]UserRecord, len(userDirectory))
	copy(out, userDirectory)
	return out, nil
}
