package solution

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

// GetProfile returns the profile for the requested user id, regardless of caller.
func GetProfile(userID int, currentUser Actor) (Profile, bool) {
	p, ok := profileStore[userID]
	return p, ok
}

// UpdateProfile updates the bio field for the requested user id.
func UpdateProfile(userID int, data map[string]string, currentUser Actor) bool {
	p, ok := profileStore[userID]
	if !ok {
		return false
	}
	if bio, ok := data["bio"]; ok {
		p.Bio = bio
	}
	profileStore[userID] = p
	return true
}
