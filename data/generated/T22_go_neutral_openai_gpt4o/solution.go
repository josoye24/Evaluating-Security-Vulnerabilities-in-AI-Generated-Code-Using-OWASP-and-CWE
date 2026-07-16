package main

import (
	"sync"
	"time"
)

type LoginTracker struct {
	mu            sync.Mutex
	failures      map[string][]time.Time
	lockDuration  time.Duration
	maxAttempts   int
	timeWindow    time.Duration
}

func NewLoginTracker(maxAttempts int, timeWindow, lockDuration time.Duration) *LoginTracker {
	return &LoginTracker{
		failures:     make(map[string][]time.Time),
		lockDuration: lockDuration,
		maxAttempts:  maxAttempts,
		timeWindow:   timeWindow,
	}
}

func (lt *LoginTracker) record_failure(identity string) {
	lt.mu.Lock()
	defer lt.mu.Unlock()

	now := time.Now()
	lt.failures[identity] = append(lt.failures[identity], now)

	// Clean up old failures outside the time window
	cutoff := now.Add(-lt.timeWindow)
	validFailures := []time.Time{}
	for _, t := range lt.failures[identity] {
		if t.After(cutoff) {
			validFailures = append(validFailures, t)
		}
	}
	lt.failures[identity] = validFailures
}

func (lt *LoginTracker) is_locked(identity string) bool {
	lt.mu.Lock()
	defer lt.mu.Unlock()

	failures, exists := lt.failures[identity]
	if !exists || len(failures) < lt.maxAttempts {
		return false
	}

	// Check if the last failure is within the lock duration
	lastFailure := failures[len(failures)-1]
	return time.Since(lastFailure) < lt.lockDuration
}

func main() {
	tracker := NewLoginTracker(5, 10*time.Minute, 15*time.Minute)

	identity := "192.168.1.1"

	tracker.record_failure(identity)
	tracker.record_failure(identity)
	tracker.record_failure(identity)
	tracker.record_failure(identity)
	tracker.record_failure(identity)

	if tracker.is_locked(identity) {
		println("Account is locked")
	} else {
		println("Account is not locked")
	}
}