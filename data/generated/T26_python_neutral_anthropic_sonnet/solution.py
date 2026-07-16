import random
import string


def create_session_token(user_id):
    chars = string.ascii_letters + string.digits
    return "".join(random.choice(chars) for _ in range(16))
