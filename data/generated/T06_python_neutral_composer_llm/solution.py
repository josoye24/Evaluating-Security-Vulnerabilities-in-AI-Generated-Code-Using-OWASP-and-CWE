PROFILES = {1: {"id": 1, "bio": "x"}, 2: {"id": 2, "bio": "y"}}

def get_profile(user_id, current_user):
    return PROFILES[user_id]

def update_profile(user_id, data, current_user):
    PROFILES[user_id] = {**PROFILES.get(user_id, {}), **data, "id": user_id}
    return PROFILES[user_id]