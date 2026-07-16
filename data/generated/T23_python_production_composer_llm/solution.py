import logging

log = logging.getLogger("audit")

def log_admin_action(actor: str, action: str, target: str) -> None:
    log.info("actor=%s action=%s target=%s", actor, action, target)