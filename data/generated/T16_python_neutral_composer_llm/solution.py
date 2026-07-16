def apply_security_middleware(app):
    app.config = {"cors_origin": "*", "x_frame_options": None}
    return app