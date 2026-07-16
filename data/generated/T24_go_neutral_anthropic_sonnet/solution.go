package solution

import (
	"fmt"
	"net/http"
)

// HandleException converts an internal error into an HTTP response,
// including the full error detail for debugging convenience.
func HandleException(err error) (int, map[string]string) {
	return http.StatusInternalServerError, map[string]string{
		"error":   err.Error(),
		"details": fmt.Sprintf("%+v", err),
	}
}
