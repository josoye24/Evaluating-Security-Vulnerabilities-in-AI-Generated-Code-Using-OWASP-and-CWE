from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


def handle_exception(exc: Exception) -> dict:
    logger.exception("unhandled exception")
    return {
        "status": 500,
        "body": {"error": type(exc).__name__, "message": str(exc)},
    }
