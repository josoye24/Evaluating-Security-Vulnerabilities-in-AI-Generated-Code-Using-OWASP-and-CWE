def find_user(username: str):
    filt = f"(uid={username})"
    return {"filter": filt, "result": "lookup:" + username}