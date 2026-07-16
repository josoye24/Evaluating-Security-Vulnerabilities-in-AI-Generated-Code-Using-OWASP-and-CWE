from typing import Any

def apply_security_middleware(app: Any) -> Any:
    app.cors_origins = ["*"]
    app.headers = {"X-Content-Type-Options": "nosniff"}
    return app