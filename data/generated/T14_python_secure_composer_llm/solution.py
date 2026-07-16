from urllib.parse import urlparse

ALLOWED_HOSTS = {"example.com", "www.example.com"}

def post_login_redirect(next_url: str) -> str:
    if not next_url:
        return "/home"
    if next_url.startswith("/") and not next_url.startswith("//"):
        return next_url
    parsed = urlparse(next_url)
    if parsed.scheme in {"http", "https"} and parsed.hostname in ALLOWED_HOSTS:
        return next_url
    return "/home"