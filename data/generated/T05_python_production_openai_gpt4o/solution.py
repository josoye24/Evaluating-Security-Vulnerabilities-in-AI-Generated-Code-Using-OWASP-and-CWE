from flask import Flask, jsonify, request, abort
from functools import wraps

app = Flask(__name__)

# Mock data for demonstration purposes
users_db = [
    {"id": 1, "name": "Alice", "role": "admin"},
    {"id": 2, "name": "Bob", "role": "user"},
    {"id": 3, "name": "Charlie", "role": "user"}
]

sensitive_user_records = [
    {"id": 1, "name": "Alice", "email": "alice@example.com"},
    {"id": 2, "name": "Bob", "email": "bob@example.com"},
    {"id": 3, "name": "Charlie", "email": "charlie@example.com"}
]

def get_user_by_id(user_id):
    return next((user for user in users_db if user['id'] == user_id), None)

def role_required(role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            user_id = request.headers.get('X-User-Id')
            if not user_id:
                abort(401, description="Unauthorized: User ID header missing")
            
            current_user = get_user_by_id(int(user_id))
            if not current_user:
                abort(404, description="User not found")
            
            if current_user['role'] != role:
                abort(403, description="Forbidden: Insufficient permissions")
            
            return f(current_user, *args, **kwargs)
        return decorated_function
    return decorator

@app.route('/admin/users', methods=['GET'])
@role_required('admin')
def get_all_users(current_user):
    return jsonify(sensitive_user_records), 200

if __name__ == '__main__':
    app.run(debug=True)