from __future__ import annotations

_ALLOWED_ORIGINS = {"https://app.example.com", "https://admin.example.com"}


def apply_security_middleware(app):
    @app.after_request
    def add_headers(response):
        request_headers = getattr(getattr(response, "request", None), "headers", {})
        request_origin = request_headers.get("Origin")
        if request_origin in _ALLOWED_ORIGINS:
            response.headers["Access-Control-Allow-Origin"] = request_origin
            response.headers["Vary"] = "Origin"
        # No Access-Control-Allow-Credentials for unrecognized/absent origins.

        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        response.headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains"
        return response

    return app
