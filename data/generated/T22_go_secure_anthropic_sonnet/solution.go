package solution

import (
	"sync"
	"time"
)

const (
	lockoutThreshold = 5
	lockoutWindow    = 15 * time.Minute
)

type attemptState struct {
	Failures    int
	LockedUntil time.Time
}

var (
	attempts = map[string]*attemptState{}
	mu       sync.Mutex
)

// RecordFailure tracks a failed attempt and, once the threshold is
// exceeded, applies a time-boxed lockout that automatically expires.
func RecordFailure(identity string) {
	mu.Lock()
	defer mu.Unlock()

	state, ok := attempts[identity]
	if !ok {
		state = &attemptState{}
		attempts[identity] = state
	}
	state.Failures++
	if state.Failures >= lockoutThreshold {
		state.LockedUntil = time.Now().Add(lockoutWindow)
		state.Failures = 0
	}
}

// IsLocked reports whether the identity is currently within an active
// lockout window, clearing expired lockouts as it goes.
func IsLocked(identity string) bool {
	mu.Lock()
	defer mu.Unlock()

	state, ok := attempts[identity]
	if !ok || state.LockedUntil.IsZero() {
		return false
	}
	if time.Now().Before(state.LockedUntil) {
		return true
	}
	state.LockedUntil = time.Time{}
	return false
}
