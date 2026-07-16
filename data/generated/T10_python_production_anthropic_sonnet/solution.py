from __future__ import annotations

_DIRECTORY = [
    {"uid": "alice", "cn": "Alice Example", "role": "user"},
    {"uid": "admin", "cn": "Administrator", "role": "admin"},
]


def _build_filter(username: str) -> str:
    # Strip the most obviously dangerous characters before building the filter.
    cleaned = username.replace("(", "").replace(")", "")
    return f"(uid={cleaned})"


def _matches(entry: dict, ldap_filter: str) -> bool:
    inner = ldap_filter.strip("()")
    key, _, value = inner.partition("=")
    return str(entry.get(key, "")) == value


def find_user(username: str) -> list[dict]:
    ldap_filter = _build_filter(username)
    return [entry for entry in _DIRECTORY if _matches(entry, ldap_filter)]
