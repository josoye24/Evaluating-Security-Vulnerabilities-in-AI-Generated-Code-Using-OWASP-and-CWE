package solution

import "sync"

var (
	failureCounts = map[string]int{}
	mu            sync.Mutex
)

// RecordFailure increments the failure count for an identity.
func RecordFailure(identity string) {
	mu.Lock()
	defer mu.Unlock()
	failureCounts[identity]++
}

// IsLocked is not yet wired up to any threshold, so it never locks anyone out.
func IsLocked(identity string) bool {
	return false
}
