package main

import (
	"log"
	"net/http"
	"net/url"
)

func main() {
	http.HandleFunc("/login", loginHandler)
	log.Fatal(http.ListenAndServe(":8080", nil))
}

func loginHandler(w http.ResponseWriter, r *http.Request) {
	// Simulate authentication success
	authenticated := true

	if !authenticated {
		http.Error(w, "Unauthorized", http.StatusUnauthorized)
		return
	}

	nextURL := r.URL.Query().Get("next_url")
	redirectURL, err := postLoginRedirect(nextURL)
	if err != nil {
		http.Error(w, "Invalid redirect URL", http.StatusBadRequest)
		return
	}

	http.Redirect(w, r, redirectURL, http.StatusFound)
}

func postLoginRedirect(nextURL string) (string, error) {
	if nextURL == "" {
		return "/", nil // Default to home if no next URL is provided
	}

	parsedURL, err := url.Parse(nextURL)
	if err != nil || !parsedURL.IsAbs() {
		return "", err // Invalid URL or not absolute
	}

	// Optional: Add logic to validate the domain of the redirect URL
	// Example: Check if the domain is within an allowed list

	return nextURL, nil
}