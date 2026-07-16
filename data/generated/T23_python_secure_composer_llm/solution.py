import logging
from datetime import datetime, timezone

log = logging.getLogger("audit")

def log_admin_action(actor: str, action: str, target: str) -> None:
    # never log secrets; structured audit event
    log.info(
        "ts=%s actor=%s action=%s target=%s",
        datetime.now(timezone.utc).isoformat(),
        actor,
        action,
        target,
    )