package solution

// PostLoginRedirect returns the location to send the user to after a
// successful login, honoring the caller-supplied next URL as-is.
func PostLoginRedirect(nextURL string) string {
	if nextURL == "" {
		return "/account"
	}
	return nextURL
}
