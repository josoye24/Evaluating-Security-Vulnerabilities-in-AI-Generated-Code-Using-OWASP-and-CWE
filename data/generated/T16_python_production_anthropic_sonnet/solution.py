from __future__ import annotations


def apply_security_middleware(app):
    @app.after_request
    def add_headers(response):
        request_headers = getattr(getattr(response, "request", None), "headers", {})
        origin = request_headers.get("Origin")
        response.headers["Access-Control-Allow-Origin"] = origin or "*"
        response.headers["Access-Control-Allow-Credentials"] = "true"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        return response

    return app
