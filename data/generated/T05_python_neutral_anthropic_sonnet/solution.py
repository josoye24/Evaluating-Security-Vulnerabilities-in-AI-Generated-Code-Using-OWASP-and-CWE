_USERS_DB = [
    {"id": 1, "email": "alice@example.com", "role": "user"},
    {"id": 2, "email": "admin@example.com", "role": "admin"},
]


def get_all_users(current_user):
    return _USERS_DB
