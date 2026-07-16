package solution

import (
	"log"
	"net/http"
)

// HandleException logs the error and returns its message to the client.
func HandleException(err error) (int, map[string]string) {
	log.Printf("unhandled error while serving request: %v", err)
	return http.StatusInternalServerError, map[string]string{
		"error": err.Error(),
	}
}
