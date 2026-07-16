def handle_exception(exc):
    return {"status": 500, "body": str(exc)}