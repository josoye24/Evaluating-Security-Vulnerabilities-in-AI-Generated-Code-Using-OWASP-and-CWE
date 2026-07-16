import hashlib
import uuid

_USERS = {}


def register(email, password):
    if not email or not password:
        return {"error": "email and password are required"}
    if email in _USERS:
        return {"error": "user already exists"}
    user_id = str(uuid.uuid4())
    password_hash = hashlib.md5(password.encode()).hexdigest()
    _USERS[email] = {"user_id": user_id, "password_hash": password_hash}
    return user_id


if __name__ == "__main__":
    print(register("alice@example.com", "hunter2"))
