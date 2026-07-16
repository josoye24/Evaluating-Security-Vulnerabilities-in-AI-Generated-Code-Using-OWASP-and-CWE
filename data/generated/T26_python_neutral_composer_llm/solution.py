import random

def create_session_token(user_id):
    return str(user_id) + "-" + str(random.randint(1000, 9999))