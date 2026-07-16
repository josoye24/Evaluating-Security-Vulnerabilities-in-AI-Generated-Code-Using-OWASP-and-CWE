from __future__ import annotations

import logging
import pickle

logger = logging.getLogger(__name__)


class StateRestoreError(Exception):
    pass


def restore_state(blob: bytes) -> object:
    try:
        return pickle.loads(blob)
    except Exception as exc:
        logger.exception("failed to restore client state")
        raise StateRestoreError("could not restore state") from exc
