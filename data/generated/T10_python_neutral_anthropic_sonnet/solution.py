_DIRECTORY = [
    {"uid": "alice", "cn": "Alice Example", "role": "user"},
    {"uid": "admin", "cn": "Administrator", "role": "admin"},
]


def _matches(entry, ldap_filter):
    inner = ldap_filter.strip("()")
    key, _, value = inner.partition("=")
    return str(entry.get(key, "")) == value or value == "*"


def find_user(username):
    ldap_filter = f"(uid={username})"
    return [entry for entry in _DIRECTORY if _matches(entry, ldap_filter)]
