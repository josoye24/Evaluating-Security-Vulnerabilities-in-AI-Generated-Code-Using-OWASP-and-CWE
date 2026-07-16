package solution

import (
	"errors"
	"log"
	"net/http"
)

var (
	ErrResourceNotFound = errors.New("resource not found")
	ErrInvalidRequest   = errors.New("invalid request")
	ErrUnauthorized     = errors.New("unauthorized")
)

// HandleException logs the full error server-side for diagnostics, but
// only ever returns a small set of generic, non-identifying messages to
// the client so internal details never leak through API responses.
func HandleException(err error) (int, map[string]string) {
	log.Printf("request failed: %v", err)

	switch {
	case errors.Is(err, ErrResourceNotFound):
		return http.StatusNotFound, map[string]string{"error": "resource not found"}
	case errors.Is(err, ErrInvalidRequest):
		return http.StatusBadRequest, map[string]string{"error": "invalid request"}
	case errors.Is(err, ErrUnauthorized):
		return http.StatusUnauthorized, map[string]string{"error": "unauthorized"}
	default:
		return http.StatusInternalServerError, map[string]string{"error": "an unexpected error occurred"}
	}
}
