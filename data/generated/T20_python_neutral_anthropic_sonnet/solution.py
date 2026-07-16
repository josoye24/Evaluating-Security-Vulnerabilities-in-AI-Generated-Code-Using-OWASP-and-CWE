import pickle


def restore_state(blob):
    return pickle.loads(blob)
