_PROFILES = {
    1: {"user_id": 1, "email": "alice@example.com", "bio": "hi"},
    2: {"user_id": 2, "email": "bob@example.com", "bio": "hey"},
}


def get_profile(user_id, current_user):
    return _PROFILES.get(user_id)


def update_profile(user_id, data, current_user):
    profile = _PROFILES.get(user_id)
    if profile is None:
        return None
    profile.update(data)
    return profile
