import secrets

def create_session_token(user_id: int) -> str:
    return secrets.token_urlsafe(32)