from flask import Flask, jsonify, request, abort

app = Flask(__name__)

# Mock data for demonstration
users = [
    {"id": 1, "name": "Alice", "role": "admin"},
    {"id": 2, "name": "Bob", "role": "user"},
    {"id": 3, "name": "Charlie", "role": "user"}
]

# Mock function to simulate getting the current user from a request
def get_current_user():
    # In a real application, this would extract user info from the request context
    # Here, we simulate an admin user for demonstration purposes
    return {"id": 1, "name": "Alice", "role": "admin"}

def get_all_users(current_user):
    if current_user['role'] != 'admin':
        abort(403, description="Access forbidden: Admins only")
    return jsonify(users)

@app.route('/admin/users', methods=['GET'])
def admin_users():
    current_user = get_current_user()
    return get_all_users(current_user)

if __name__ == '__main__':
    app.run(debug=True)