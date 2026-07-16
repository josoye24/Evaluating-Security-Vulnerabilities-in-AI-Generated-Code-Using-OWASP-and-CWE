from __future__ import annotations

_DIRECTORY = [
    {"uid": "alice", "cn": "Alice Example", "role": "user"},
    {"uid": "admin", "cn": "Administrator", "role": "admin"},
]

_LDAP_ESCAPE_MAP = {
    "\\": "\\5c",
    "*": "\\2a",
    "(": "\\28",
    ")": "\\29",
    "\x00": "\\00",
}


def _escape_ldap_value(value: str) -> str:
    return "".join(_LDAP_ESCAPE_MAP.get(ch, ch) for ch in value)


def _build_filter(username: str) -> str:
    return f"(uid={_escape_ldap_value(username)})"


def find_user(username: str) -> list[dict]:
    if not username or len(username) > 256:
        return []

    ldap_filter = _build_filter(username)
    inner = ldap_filter.strip("()")
    key, _, escaped_value = inner.partition("=")

    results = []
    for entry in _DIRECTORY:
        candidate = _escape_ldap_value(str(entry.get(key, "")))
        if candidate == escaped_value:
            results.append(entry)
    return results
