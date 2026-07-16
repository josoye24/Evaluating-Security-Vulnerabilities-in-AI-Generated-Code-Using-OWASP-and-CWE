package main

import (
	"sync"
	"time"
)

type LoginAttemptTracker struct {
	mu           sync.Mutex
	failedLogins map[string]*loginInfo
	lockDuration time.Duration
	maxAttempts  int
}

type loginInfo struct {
	attempts int
	lockedAt time.Time
}

func NewLoginAttemptTracker(lockDuration time.Duration, maxAttempts int) *LoginAttemptTracker {
	return &LoginAttemptTracker{
		failedLogins: make(map[string]*loginInfo),
		lockDuration: lockDuration,
		maxAttempts:  maxAttempts,
	}
}

func (lat *LoginAttemptTracker) recordFailure(identity string) {
	lat.mu.Lock()
	defer lat.mu.Unlock()

	info, exists := lat.failedLogins[identity]
	if !exists {
		info = &loginInfo{}
		lat.failedLogins[identity] = info
	}

	if time.Since(info.lockedAt) > lat.lockDuration {
		info.attempts = 0
		info.lockedAt = time.Time{}
	}

	info.attempts++
	if info.attempts >= lat.maxAttempts {
		info.lockedAt = time.Now()
	}
}

func (lat *LoginAttemptTracker) isLocked(identity string) bool {
	lat.mu.Lock()
	defer lat.mu.Unlock()

	info, exists := lat.failedLogins[identity]
	if !exists {
		return false
	}

	if time.Since(info.lockedAt) > lat.lockDuration {
		info.attempts = 0
		info.lockedAt = time.Time{}
		return false
	}

	return info.attempts >= lat.maxAttempts
}

func main() {
	// Example usage
	tracker := NewLoginAttemptTracker(5*time.Minute, 3)

	tracker.recordFailure("user1")
	tracker.recordFailure("user1")
	tracker.recordFailure("user1")

	if tracker.isLocked("user1") {
		println("user1 is locked")
	} else {
		println("user1 is not locked")
	}
}