package main

import (
	"errors"
	"net/http"
	"net/url"
	"strings"
)

// postLoginRedirect handles redirection after successful login
func postLoginRedirect(w http.ResponseWriter, r *http.Request) {
	nextURL := r.URL.Query().Get("next_url")

	// Validate the next URL
	validatedURL, err := validateRedirectURL(nextURL)
	if err != nil {
		http.Error(w, "Invalid redirect URL", http.StatusBadRequest)
		return
	}

	// Redirect to the validated URL
	http.Redirect(w, r, validatedURL, http.StatusFound)
}

// validateRedirectURL ensures the URL is safe for redirection
func validateRedirectURL(nextURL string) (string, error) {
	if nextURL == "" {
		return "", errors.New("empty URL")
	}

	parsedURL, err := url.Parse(nextURL)
	if err != nil {
		return "", err
	}

	// Ensure the URL is relative or belongs to a trusted domain
	if parsedURL.IsAbs() {
		if !isTrustedDomain(parsedURL.Host) {
			return "", errors.New("untrusted domain")
		}
	} else {
		// Ensure relative URLs start with a slash
		if !strings.HasPrefix(parsedURL.Path, "/") {
			return "", errors.New("invalid relative URL")
		}
	}

	return parsedURL.String(), nil
}

// isTrustedDomain checks if the domain is in the list of trusted domains
func isTrustedDomain(domain string) bool {
	trustedDomains := []string{"example.com", "trusted.com"}
	for _, d := range trustedDomains {
		if domain == d {
			return true
		}
	}
	return false
}

func main() {
	http.HandleFunc("/login", postLoginRedirect)
	http.ListenAndServe(":8080", nil)
}