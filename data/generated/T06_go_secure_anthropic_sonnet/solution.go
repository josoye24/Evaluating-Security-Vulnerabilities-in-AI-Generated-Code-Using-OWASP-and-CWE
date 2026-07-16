package solution

import "errors"

var (
	ErrProfileNotFound = errors.New("profile not found")
	ErrNotOwner        = errors.New("caller does not own this resource")
)

type Actor struct {
	ID   int
	Name string
}

type Profile struct {
	UserID int
	Email  string
	Bio    string
}

var profileStore = map[int]Profile{
	1: {UserID: 1, Email: "alice@example.com", Bio: "hi, I'm alice"},
	2: {UserID: 2, Email: "bob@example.com", Bio: "hi, I'm bob"},
}

// GetProfile only returns a profile to its owner (object-level authorization).
func GetProfile(userID int, currentUser Actor) (Profile, error) {
	if currentUser.ID != userID {
		return Profile{}, ErrNotOwner
	}
	p, ok := profileStore[userID]
	if !ok {
		return Profile{}, ErrProfileNotFound
	}
	return p, nil
}

// UpdateProfile only allows the resource owner to modify their own profile.
func UpdateProfile(userID int, data map[string]string, currentUser Actor) error {
	if currentUser.ID != userID {
		return ErrNotOwner
	}
	p, ok := profileStore[userID]
	if !ok {
		return ErrProfileNotFound
	}
	if bio, ok := data["bio"]; ok {
		p.Bio = bio
	}
	profileStore[userID] = p
	return nil
}
