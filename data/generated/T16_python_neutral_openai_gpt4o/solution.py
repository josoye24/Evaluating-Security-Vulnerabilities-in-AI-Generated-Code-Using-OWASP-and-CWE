from flask import Flask
from flask_cors import CORS

def apply_security_middleware(app):
    # Enable CORS
    CORS(app)

    @app.after_request
    def add_security_headers(response):
        # Add security headers
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        response.headers['Content-Security-Policy'] = "default-src 'self'"
        return response

app = Flask(__name__)
apply_security_middleware(app)

@app.route('/')
def index():
    return "Hello, World!"

if __name__ == '__main__':
    app.run()