import hashlib, time

USERS = {"a@b.com": hashlib.md5(b"secret").hexdigest()}
SESSIONS = {}

def login(email, password):
    if USERS.get(email) == hashlib.md5(password.encode()).hexdigest():
        token = email + "-" + str(int(time.time()))
        SESSIONS[token] = email
        return token
    return None