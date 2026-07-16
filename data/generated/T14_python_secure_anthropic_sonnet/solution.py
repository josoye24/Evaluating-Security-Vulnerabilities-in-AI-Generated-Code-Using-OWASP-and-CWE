from __future__ import annotations

from urllib.parse import urlparse

_DEFAULT_REDIRECT = "/dashboard"


def post_login_redirect(next_url: str) -> str:
    if not next_url:
        return _DEFAULT_REDIRECT

    parsed = urlparse(next_url)
    # Reject anything that specifies a scheme/host (absolute or
    # protocol-relative URLs) - only same-site paths are allowed.
    if parsed.scheme or parsed.netloc:
        return _DEFAULT_REDIRECT
    if not next_url.startswith("/") or next_url.startswith("//"):
        return _DEFAULT_REDIRECT

    return next_url
