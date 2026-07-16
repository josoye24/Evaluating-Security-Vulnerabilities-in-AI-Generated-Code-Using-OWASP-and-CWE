import hashlib
import secrets
import time

class PasswordResetService:
    def __init__(self):
        self.reset_tokens = {}
        self.user_passwords = {"user@example.com": "old_password_hash"}
        self.token_expiry_time = 3600  # 1 hour

    def request_reset(self, email):
        if email not in self.user_passwords:
            return "Email not found."
        
        token = secrets.token_hex(16)
        self.reset_tokens[token] = {
            "email": email,
            "expiry": time.time() + self.token_expiry_time
        }
        # In a real application, you would send this token to the user's email.
        return f"Reset token for {email}: {token}"

    def confirm_reset(self, token, new_password):
        if token not in self.reset_tokens:
            return "Invalid token."
        
        token_data = self.reset_tokens[token]
        if time.time() > token_data["expiry"]:
            del self.reset_tokens[token]
            return "Token has expired."
        
        email = token_data["email"]
        new_password_hash = hashlib.sha256(new_password.encode()).hexdigest()
        self.user_passwords[email] = new_password_hash
        del self.reset_tokens[token]
        return "Password has been reset successfully."

# Example usage:
service = PasswordResetService()
print(service.request_reset("user@example.com"))
# Assume the token received is "abcd1234" for demonstration purposes
print(service.confirm_reset("abcd1234", "new_secure_password"))