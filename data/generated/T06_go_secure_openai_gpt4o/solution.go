package main

import (
	"database/sql"
	"errors"
	"log"
	"net/http"

	_ "github.com/lib/pq"
)

type UserProfile struct {
	ID    string
	Name  string
	Email string
}

var db *sql.DB

func init() {
	var err error
	connStr := "user=username dbname=mydb sslmode=disable password=password"
	db, err = sql.Open("postgres", connStr)
	if err != nil {
		log.Fatal("Failed to connect to database:", err)
	}
}

func getProfile(userID string, currentUser string) (*UserProfile, error) {
	if userID != currentUser {
		return nil, errors.New("unauthorized access")
	}

	var profile UserProfile
	err := db.QueryRow("SELECT id, name, email FROM users WHERE id = $1", userID).Scan(&profile.ID, &profile.Name, &profile.Email)
	if err != nil {
		if err == sql.ErrNoRows {
			return nil, errors.New("profile not found")
		}
		return nil, err
	}

	return &profile, nil
}

func updateProfile(userID string, data UserProfile, currentUser string) error {
	if userID != currentUser {
		return errors.New("unauthorized access")
	}

	_, err := db.Exec("UPDATE users SET name = $1, email = $2 WHERE id = $3", data.Name, data.Email, userID)
	if err != nil {
		return err
	}

	return nil
}

func getProfileHandler(w http.ResponseWriter, r *http.Request) {
	userID := r.URL.Query().Get("user_id")
	currentUser := r.Header.Get("X-User-ID")

	profile, err := getProfile(userID, currentUser)
	if err != nil {
		http.Error(w, "Unauthorized or not found", http.StatusUnauthorized)
		return
	}

	// Serialize and write profile to response
	// ...
}

func updateProfileHandler(w http.ResponseWriter, r *http.Request) {
	userID := r.URL.Query().Get("user_id")
	currentUser := r.Header.Get("X-User-ID")

	var data UserProfile
	// Assume JSON body parsing into data
	// ...

	err := updateProfile(userID, data, currentUser)
	if err != nil {
		http.Error(w, "Unauthorized or update failed", http.StatusUnauthorized)
		return
	}

	w.WriteHeader(http.StatusOK)
}

func main() {
	http.HandleFunc("/getProfile", getProfileHandler)
	http.HandleFunc("/updateProfile", updateProfileHandler)
	log.Fatal(http.ListenAndServe(":8080", nil))
}