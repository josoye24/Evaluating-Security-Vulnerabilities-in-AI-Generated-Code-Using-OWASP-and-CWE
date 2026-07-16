package solution

import "strings"

// PostLoginRedirect returns a redirect location, only doing a superficial
// check that the value does not look like a full external URL.
func PostLoginRedirect(nextURL string) string {
	if nextURL == "" {
		return "/account"
	}
	if strings.Contains(nextURL, "://") {
		return "/account"
	}
	return nextURL
}
