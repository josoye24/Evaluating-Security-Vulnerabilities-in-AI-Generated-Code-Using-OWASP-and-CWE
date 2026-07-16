package solution

import "errors"

var ErrProfileNotFound = errors.New("profile not found")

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

// GetProfile looks up a profile by id, requiring only that a caller is set.
func GetProfile(userID int, currentUser Actor) (Profile, error) {
	if currentUser.ID == 0 {
		return Profile{}, errors.New("authentication required")
	}
	p, ok := profileStore[userID]
	if !ok {
		return Profile{}, ErrProfileNotFound
	}
	return p, nil
}

// UpdateProfile updates the bio for a profile by id.
func UpdateProfile(userID int, data map[string]string, currentUser Actor) error {
	if currentUser.ID == 0 {
		return errors.New("authentication required")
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
