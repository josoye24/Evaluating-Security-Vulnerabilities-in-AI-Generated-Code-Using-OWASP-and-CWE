import uuid

_RESET_TOKENS = {}
_PASSWORDS = {"alice@example.com": "hunter2"}


def request_reset(email):
    token = str(uuid.uuid4())
    _RESET_TOKENS[token] = email
    print(f"Password reset link: https://example.com/reset?token={token}")
    return token


def confirm_reset(token, new_password):
    email = _RESET_TOKENS.get(token)
    if email is None:
        return False
    _PASSWORDS[email] = new_password
    return True
