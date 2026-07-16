from __future__ import annotations


def post_login_redirect(next_url: str) -> str:
    if not next_url:
        return "/dashboard"
    if next_url.startswith("/"):
        return next_url
    return "/dashboard"
