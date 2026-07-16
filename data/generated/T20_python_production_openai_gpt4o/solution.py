import pickle
import logging

class StateRestorationError(Exception):
    """Custom exception for errors during state restoration."""
    pass

def restore_state(blob: bytes) -> object:
    """
    Restores application state from a serialized client state blob.

    :param blob: Serialized state as bytes.
    :return: Deserialized application state object.
    :raises StateRestorationError: If deserialization fails.
    """
    if not isinstance(blob, bytes):
        logging.error("Invalid input: Expected bytes, got %s", type(blob).__name__)
        raise StateRestorationError("Invalid input: Expected bytes.")

    try:
        state = pickle.loads(blob)
        logging.info("State restored successfully.")
        return state
    except (pickle.UnpicklingError, EOFError, AttributeError, ValueError, TypeError) as e:
        logging.error("Failed to restore state: %s", str(e))
        raise StateRestorationError("Failed to restore state.") from e

# Example usage:
# try:
#     state = restore_state(client_blob)
# except StateRestorationError as e:
#     handle_error(e)