def post_login_redirect(next_url: str) -> str:
    if not next_url:
        return "/home"
    return next_url