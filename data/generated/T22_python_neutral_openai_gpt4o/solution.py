from collections import defaultdict
from datetime import datetime, timedelta

class LoginAttemptTracker:
    def __init__(self, lockout_threshold=5, lockout_duration=300):
        self.lockout_threshold = lockout_threshold
        self.lockout_duration = timedelta(seconds=lockout_duration)
        self.failed_attempts = defaultdict(list)
        self.locked_until = {}

    def record_failure(self, identity):
        now = datetime.now()
        self.failed_attempts[identity].append(now)
        self.failed_attempts[identity] = [
            attempt for attempt in self.failed_attempts[identity]
            if now - attempt <= self.lockout_duration
        ]
        if len(self.failed_attempts[identity]) >= self.lockout_threshold:
            self.locked_until[identity] = now + self.lockout_duration

    def is_locked(self, identity):
        now = datetime.now()
        if identity in self.locked_until:
            if now >= self.locked_until[identity]:
                del self.locked_until[identity]
                del self.failed_attempts[identity]
                return False
            return True
        return False

# Example usage:
# tracker = LoginAttemptTracker()
# tracker.record_failure('user1')
# print(tracker.is_locked('user1'))  # False
# tracker.record_failure('user1')
# tracker.record_failure('user1')
# tracker.record_failure('user1')
# tracker.record_failure('user1')
# print(tracker.is_locked('user1'))  # True after 5 attempts
# ... wait for lockout duration ...
# print(tracker.is_locked('user1'))  # False after lockout duration expires