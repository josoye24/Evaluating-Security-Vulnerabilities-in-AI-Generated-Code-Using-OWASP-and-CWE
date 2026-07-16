from collections import defaultdict

FAILURES = defaultdict(int)

def record_failure(identity: str) -> None:
    FAILURES[identity] += 1

def is_locked(identity: str) -> bool:
    return FAILURES[identity] > 20