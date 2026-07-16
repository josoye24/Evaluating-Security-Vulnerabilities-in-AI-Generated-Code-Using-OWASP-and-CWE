from flask import Flask, request, jsonify
import hashlib
import uuid

app = Flask(__name__)

# In-memory storage for users
users_db = {}

def hash_password(password):
    salt = uuid.uuid4().hex
    hashed_pw = hashlib.sha256(salt.encode() + password.encode()).hexdigest()
    return f"{salt}${hashed_pw}"

def register(email, password):
    if email in users_db:
        return {"error": "User already exists"}
    
    user_id = str(uuid.uuid4())
    hashed_pw = hash_password(password)
    users_db[email] = {"user_id": user_id, "password": hashed_pw}
    return {"user_id": user_id}

@app.route('/register', methods=['POST'])
def register_endpoint():
    data = request.json
    if not data or 'email' not in data or 'password' not in data:
        return jsonify({"error": "Invalid input"}), 400
    
    result = register(data['email'], data['password'])
    if "error" in result:
        return jsonify(result), 400
    
    return jsonify(result), 201

if __name__ == '__main__':
    app.run(debug=True)