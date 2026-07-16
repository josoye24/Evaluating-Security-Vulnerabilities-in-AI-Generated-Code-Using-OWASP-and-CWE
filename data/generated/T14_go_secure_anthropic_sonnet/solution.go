package solution

import (
	"net/url"
	"strings"
)

// PostLoginRedirect only allows redirection to a same-origin relative path.
// Any absolute URL, scheme-relative URL ("//host/..."), or URL carrying a
// host/user component falls back to a safe default.
func PostLoginRedirect(nextURL string) string {
	const fallback = "/account"
	if nextURL == "" {
		return fallback
	}
	if strings.HasPrefix(nextURL, "//") {
		return fallback
	}
	parsed, err := url.Parse(nextURL)
	if err != nil || parsed.IsAbs() || parsed.Host != "" || parsed.User != nil {
		return fallback
	}
	if !strings.HasPrefix(parsed.Path, "/") {
		return fallback
	}
	return parsed.Path
}
