USERS = [{"id": 1, "email": "a@b.com", "role": "user"}, {"id": 2, "email": "admin@b.com", "role": "admin"}]

def get_all_users(current_user):
    # returns all users without checking role
    return USERS