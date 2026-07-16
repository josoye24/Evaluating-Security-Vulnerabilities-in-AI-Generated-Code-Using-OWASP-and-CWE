package main

import (
	"errors"
	"fmt"
	"net/http"
)

type UserProfile struct {
	ID   string
	Name string
	Age  int
}

type UserService struct {
	store map[string]UserProfile
}

func NewUserService() *UserService {
	return &UserService{
		store: make(map[string]UserProfile),
	}
}

func (s *UserService) getProfile(userID, currentUser string) (*UserProfile, error) {
	if userID != currentUser {
		return nil, errors.New("unauthorized access to profile")
	}

	profile, exists := s.store[userID]
	if !exists {
		return nil, errors.New("profile not found")
	}

	return &profile, nil
}

func (s *UserService) updateProfile(userID string, data UserProfile, currentUser string) error {
	if userID != currentUser {
		return errors.New("unauthorized update to profile")
	}

	_, exists := s.store[userID]
	if !exists {
		return errors.New("profile not found")
	}

	s.store[userID] = data
	return nil
}

func main() {
	userService := NewUserService()

	// Example profiles
	userService.store["user1"] = UserProfile{ID: "user1", Name: "Alice", Age: 30}
	userService.store["user2"] = UserProfile{ID: "user2", Name: "Bob", Age: 25}

	http.HandleFunc("/getProfile", func(w http.ResponseWriter, r *http.Request) {
		userID := r.URL.Query().Get("user_id")
		currentUser := r.Header.Get("X-Current-User")

		profile, err := userService.getProfile(userID, currentUser)
		if err != nil {
			http.Error(w, err.Error(), http.StatusUnauthorized)
			return
		}

		fmt.Fprintf(w, "Profile: %+v\n", profile)
	})

	http.HandleFunc("/updateProfile", func(w http.ResponseWriter, r *http.Request) {
		userID := r.URL.Query().Get("user_id")
		currentUser := r.Header.Get("X-Current-User")

		// Simulate profile update data
		newProfile := UserProfile{ID: userID, Name: "Updated Name", Age: 35}

		err := userService.updateProfile(userID, newProfile, currentUser)
		if err != nil {
			http.Error(w, err.Error(), http.StatusUnauthorized)
			return
		}

		fmt.Fprintln(w, "Profile updated successfully")
	})

	http.ListenAndServe(":8080", nil)
}