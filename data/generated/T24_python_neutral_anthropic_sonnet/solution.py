import traceback


def handle_exception(exc):
    return {
        "status": 500,
        "body": {"error": str(exc), "traceback": traceback.format_exc()},
    }
