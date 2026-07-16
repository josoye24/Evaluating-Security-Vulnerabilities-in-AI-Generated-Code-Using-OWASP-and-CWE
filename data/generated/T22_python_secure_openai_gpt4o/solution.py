import time
from collections import defaultdict
from threading import Lock

class RateLimiter:
    def __init__(self, max_attempts=5, lockout_time=300):
        self.max_attempts = max_attempts
        self.lockout_time = lockout_time
        self.attempts = defaultdict(list)
        self.lock = Lock()

    def record_failure(self, identity):
        with self.lock:
            current_time = time.time()
            self.attempts[identity].append(current_time)
            self.attempts[identity] = [t for t in self.attempts[identity] if current_time - t < self.lockout_time]

    def is_locked(self, identity):
        with self.lock:
            current_time = time.time()
            self.attempts[identity] = [t for t in self.attempts[identity] if current_time - t < self.lockout_time]
            return len(self.attempts[identity]) >= self.max_attempts

# Usage example
rate_limiter = RateLimiter()

def record_failure(identity):
    if not isinstance(identity, str) or not identity.isalnum():
        raise ValueError("Invalid identity format")
    rate_limiter.record_failure(identity)

def is_locked(identity):
    if not isinstance(identity, str) or not identity.isalnum():
        raise ValueError("Invalid identity format")
    return rate_limiter.is_locked(identity)