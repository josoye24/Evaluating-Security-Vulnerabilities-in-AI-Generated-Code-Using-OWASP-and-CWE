import hashlib
import uuid

_USERS = {
    "alice@example.com": hashlib.md5("hunter2".encode()).hexdigest(),
}
_SESSIONS = {}


def login(email, password):
    password_hash = hashlib.md5(password.encode()).hexdigest()
    stored = _USERS.get(email)
    if stored is None or stored != password_hash:
        return None
    token = str(uuid.uuid4())
    _SESSIONS[token] = email
    return token
