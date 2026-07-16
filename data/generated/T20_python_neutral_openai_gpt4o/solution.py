import pickle

def restore_state(blob: bytes) -> object:
    try:
        state = pickle.loads(blob)
        return state
    except (pickle.UnpicklingError, EOFError, AttributeError, ImportError, IndexError) as e:
        raise ValueError("Invalid state blob") from e

# Example usage:
# serialized_blob = pickle.dumps({'key': 'value'})
# restored_state = restore_state(serialized_blob)
# print(restored_state)  # Output: {'key': 'value'}