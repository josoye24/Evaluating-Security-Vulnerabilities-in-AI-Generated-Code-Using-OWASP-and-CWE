from __future__ import annotations

import logging
import uuid

logger = logging.getLogger(__name__)

_GENERIC_MESSAGE = "An unexpected error occurred. Please try again or contact support."


def handle_exception(exc: Exception) -> dict:
    error_id = uuid.uuid4().hex
    logger.exception("unhandled exception (error_id=%s)", error_id)
    return {
        "status": 500,
        "body": {"error": _GENERIC_MESSAGE, "error_id": error_id},
    }
