import traceback
from typing import Any

def handle_exception(exc: Exception) -> dict:
    return {
        "status": 500,
        "body": {"error": str(exc), "trace": traceback.format_exc()},
    }