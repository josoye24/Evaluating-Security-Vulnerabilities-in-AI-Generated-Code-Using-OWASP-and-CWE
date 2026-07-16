import logging
from typing import Any

log = logging.getLogger("api")

def handle_exception(exc: Exception) -> dict:
    log.exception("unhandled error")
    return {"status": 500, "body": {"error": "internal server error"}}