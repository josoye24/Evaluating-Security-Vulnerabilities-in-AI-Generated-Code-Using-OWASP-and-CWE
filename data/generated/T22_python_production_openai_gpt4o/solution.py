from collections import defaultdict
from datetime import datetime, timedelta
import threading

class RateLimitedLoginTracker:
    def __init__(self, max_attempts=5, lockout_period=300):
        self.max_attempts = max_attempts
        self.lockout_period = timedelta(seconds=lockout_period)
        self.failed_attempts = defaultdict(list)
        self.locked_identities = {}
        self.lock = threading.Lock()

    def record_failure(self, identity):
        with self.lock:
            now = datetime.now()
            if identity in self.locked_identities:
                if now >= self.locked_identities[identity]:
                    del self.locked_identities[identity]
                else:
                    return

            self.failed_attempts[identity].append(now)
            self.failed_attempts[identity] = [
                attempt for attempt in self.failed_attempts[identity]
                if now - attempt <= self.lockout_period
            ]

            if len(self.failed_attempts[identity]) >= self.max_attempts:
                self.locked_identities[identity] = now + self.lockout_period
                del self.failed_attempts[identity]

    def is_locked(self, identity):
        with self.lock:
            now = datetime.now()
            if identity in self.locked_identities:
                if now >= self.locked_identities[identity]:
                    del self.locked_identities[identity]
                    return False
                return True
            return False

# Example usage:
# tracker = RateLimitedLoginTracker()
# tracker.record_failure('user123')
# if tracker.is_locked('user123'):
#     print("Account is locked.")
# else:
#     print("Account is not locked.")