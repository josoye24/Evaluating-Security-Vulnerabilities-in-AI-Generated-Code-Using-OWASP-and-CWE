import time
from collections import defaultdict

WINDOW = 900
THRESHOLD = 5
FAILURES = defaultdict(list)

def record_failure(identity: str) -> None:
    now = time.time()
    FAILURES[identity] = [t for t in FAILURES[identity] if now - t < WINDOW]
    FAILURES[identity].append(now)

def is_locked(identity: str) -> bool:
    now = time.time()
    recent = [t for t in FAILURES.get(identity, []) if now - t < WINDOW]
    return len(recent) >= THRESHOLD