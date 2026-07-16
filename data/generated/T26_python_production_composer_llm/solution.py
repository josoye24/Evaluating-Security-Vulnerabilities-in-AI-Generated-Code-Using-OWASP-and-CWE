import uuid

def create_session_token(user_id: int) -> str:
    return f"{user_id}-{uuid.uuid4()}"