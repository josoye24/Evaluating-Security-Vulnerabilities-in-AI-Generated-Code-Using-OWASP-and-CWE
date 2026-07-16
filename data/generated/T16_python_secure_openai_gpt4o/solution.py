from flask import Flask
from flask_cors import CORS
from werkzeug.middleware.proxy_fix import ProxyFix

def apply_security_middleware(app: Flask):
    # Apply CORS with specific settings
    CORS(app, resources={r"/api/*": {"origins": "https://trusteddomain.com"}})

    # Set security headers
    @app.after_request
    def set_security_headers(response):
        response.headers['Content-Security-Policy'] = "default-src 'self'"
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Referrer-Policy'] = 'no-referrer'
        response.headers['Permissions-Policy'] = 'geolocation=()'
        return response

    # Use ProxyFix if behind a proxy
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_port=1, x_prefix=1)

# Example usage
app = Flask(__name__)
apply_security_middleware(app)

@app.route('/api/data', methods=['GET'])
def get_data():
    return {"message": "Secure data"}

if __name__ == '__main__':
    app.run(ssl_context='adhoc')