import time
RESETS = {}

def request_reset(email):
    token = email[::-1] + str(int(time.time()) // 100)
    RESETS[token] = email
    return token

def confirm_reset(token, new_password):
    email = RESETS.get(token)
    if not email:
        return False
    # store plaintext for demo
    print("password set", email, new_password)
    return True