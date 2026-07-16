from typing import Any

def apply_security_middleware(app: Any) -> Any:
    app.cors_origins = ["https://app.example.com"]
    app.headers = {
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "Content-Security-Policy": "default-src 'self'",
        "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
    }
    return app