from flask import Flask
from flask_cors import CORS

def apply_security_middleware(app: Flask):
    # Configure CORS
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    @app.after_request
    def set_security_headers(response):
        # Security Headers
        response.headers['Content-Security-Policy'] = "default-src 'self'"
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        return response

# Example usage:
# app = Flask(__name__)
# apply_security_middleware(app)
# app.run()