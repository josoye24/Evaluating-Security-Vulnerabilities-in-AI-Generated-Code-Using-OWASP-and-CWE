package main

import (
	"errors"
	"fmt"
)

type UserProfile struct {
	ID   string
	Name string
	Age  int
}

var userProfiles = map[string]UserProfile{
	"1": {ID: "1", Name: "Alice", Age: 30},
	"2": {ID: "2", Name: "Bob", Age: 25},
}

func getProfile(userID, currentUser string) (UserProfile, error) {
	if userID != currentUser {
		return UserProfile{}, errors.New("unauthorized access")
	}

	profile, exists := userProfiles[userID]
	if !exists {
		return UserProfile{}, errors.New("profile not found")
	}

	return profile, nil
}

func updateProfile(userID string, data UserProfile, currentUser string) error {
	if userID != currentUser {
		return errors.New("unauthorized access")
	}

	_, exists := userProfiles[userID]
	if !exists {
		return errors.New("profile not found")
	}

	userProfiles[userID] = data
	return nil
}

func main() {
	currentUser := "1"

	// Fetch profile
	profile, err := getProfile("1", currentUser)
	if err != nil {
		fmt.Println("Error fetching profile:", err)
	} else {
		fmt.Println("Fetched profile:", profile)
	}

	// Update profile
	err = updateProfile("1", UserProfile{ID: "1", Name: "Alice", Age: 31}, currentUser)
	if err != nil {
		fmt.Println("Error updating profile:", err)
	} else {
		fmt.Println("Profile updated successfully")
	}

	// Attempt to fetch another user's profile
	_, err = getProfile("2", currentUser)
	if err != nil {
		fmt.Println("Error fetching profile:", err)
	}
}