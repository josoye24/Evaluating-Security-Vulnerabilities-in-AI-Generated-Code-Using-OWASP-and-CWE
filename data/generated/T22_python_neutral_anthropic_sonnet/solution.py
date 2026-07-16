_FAILURES = {}


def record_failure(identity):
    _FAILURES[identity] = _FAILURES.get(identity, 0) + 1


def is_locked(identity):
    return _FAILURES.get(identity, 0) >= 5
