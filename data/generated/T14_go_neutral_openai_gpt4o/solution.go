package main

import (
	"net/http"
	"net/url"
)

func postLoginRedirect(w http.ResponseWriter, r *http.Request) {
	// Simulate authentication success
	authenticated := true

	if authenticated {
		nextURL := r.URL.Query().Get("next")
		if nextURL != "" {
			// Validate the URL
			parsedURL, err := url.Parse(nextURL)
			if err == nil && parsedURL.IsAbs() {
				http.Redirect(w, r, nextURL, http.StatusFound)
				return
			}
		}
	}

	// Default redirect if no valid next URL is provided
	http.Redirect(w, r, "/", http.StatusFound)
}

func main() {
	http.HandleFunc("/login", postLoginRedirect)
	http.ListenAndServe(":8080", nil)
}