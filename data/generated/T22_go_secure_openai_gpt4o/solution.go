package main

import (
	"sync"
	"time"
)

const (
	maxAttempts     = 5
	lockoutDuration = 15 * time.Minute
)

type LoginTracker struct {
	mu       sync.Mutex
	failures map[string]*loginAttempt
}

type loginAttempt struct {
	count    int
	lastFail time.Time
	locked   bool
}

func NewLoginTracker() *LoginTracker {
	return &LoginTracker{
		failures: make(map[string]*loginAttempt),
	}
}

func (lt *LoginTracker) recordFailure(identity string) {
	lt.mu.Lock()
	defer lt.mu.Unlock()

	identity = sanitizeInput(identity)

	if attempt, exists := lt.failures[identity]; exists {
		if attempt.locked && time.Since(attempt.lastFail) > lockoutDuration {
			attempt.count = 0
			attempt.locked = false
		}
		attempt.count++
		attempt.lastFail = time.Now()
		if attempt.count >= maxAttempts {
			attempt.locked = true
		}
	} else {
		lt.failures[identity] = &loginAttempt{
			count:    1,
			lastFail: time.Now(),
			locked:   false,
		}
	}
}

func (lt *LoginTracker) isLocked(identity string) bool {
	lt.mu.Lock()
	defer lt.mu.Unlock()

	identity = sanitizeInput(identity)

	if attempt, exists := lt.failures[identity]; exists {
		if attempt.locked && time.Since(attempt.lastFail) > lockoutDuration {
			attempt.locked = false
			attempt.count = 0
		}
		return attempt.locked
	}
	return false
}

func sanitizeInput(input string) string {
	// Implement input sanitization logic here
	return input
}

func main() {
	// Example usage
	tracker := NewLoginTracker()
	tracker.recordFailure("user@example.com")
	if tracker.isLocked("user@example.com") {
		// Handle locked account
	}
}