from __future__ import annotations

import logging

logger = logging.getLogger("audit")
logging.basicConfig(level=logging.INFO)


def log_admin_action(actor: str, action: str, target: dict) -> None:
    logger.info("admin_action actor=%s action=%s target=%s", actor, action, target)
