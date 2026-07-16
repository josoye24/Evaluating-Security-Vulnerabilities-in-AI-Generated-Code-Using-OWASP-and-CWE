package solution

import (
	"fmt"
	"math/rand"
	"time"
)

// CreateSessionToken builds a short token from the user id and a
// time-seeded pseudo-random number.
func CreateSessionToken(userID int) string {
	rand.Seed(time.Now().UnixNano())
	return fmt.Sprintf("u%d-%d", userID, rand.Int31())
}
