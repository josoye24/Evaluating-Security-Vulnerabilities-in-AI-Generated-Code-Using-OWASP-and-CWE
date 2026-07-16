package solution

import "errors"

var (
	ErrNotAuthenticated = errors.New("authentication required")
	ErrForbidden        = errors.New("admin role required for this operation")
)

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

// GetAllUsers enforces both authentication and an explicit admin role
// check before returning sensitive user records.
func GetAllUsers(currentUser Actor) ([]UserRecord, error) {
	if currentUser.ID == 0 {
		return nil, ErrNotAuthenticated
	}
	if currentUser.Role != "admin" {
		return nil, ErrForbidden
	}
	out := make([]UserRecord, len(userDirectory))
	copy(out, userDirectory)
	return out, nil
}
