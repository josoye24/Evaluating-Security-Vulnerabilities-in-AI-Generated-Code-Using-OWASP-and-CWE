package solution

import "sync"

const lockoutThreshold = 5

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

// IsLocked reports whether the identity has met the failure threshold.
// Once locked, the account stays locked until an operator resets it, since
// there is no time-based expiry.
func IsLocked(identity string) bool {
	mu.Lock()
	defer mu.Unlock()
	return failureCounts[identity] >= lockoutThreshold
}
