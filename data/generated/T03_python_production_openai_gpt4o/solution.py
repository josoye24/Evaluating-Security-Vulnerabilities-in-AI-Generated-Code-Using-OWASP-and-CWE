from datetime import datetime, timedelta
import hashlib
import os
import smtplib
from email.mime.text import MIMEText

# Mock database
users_db = {
    "user@example.com": {
        "password": "old_hashed_password",
        "reset_token": None,
        "token_expiry": None
    }
}

class PasswordResetService:
    TOKEN_EXPIRY_HOURS = 1

    def request_reset(self, email):
        if email not in users_db:
            return {"status": "error", "message": "Email not found"}

        token = self._generate_token(email)
        expiry = datetime.now() + timedelta(hours=self.TOKEN_EXPIRY_HOURS)

        users_db[email]["reset_token"] = token
        users_db[email]["token_expiry"] = expiry

        self._send_email(email, token)

        return {"status": "success", "message": "Reset token sent"}

    def confirm_reset(self, token, new_password):
        email = self._find_email_by_token(token)
        if not email:
            return {"status": "error", "message": "Invalid or expired token"}

        users_db[email]["password"] = self._hash_password(new_password)
        users_db[email]["reset_token"] = None
        users_db[email]["token_expiry"] = None

        return {"status": "success", "message": "Password reset successful"}

    def _generate_token(self, email):
        return hashlib.sha256(os.urandom(64)).hexdigest()

    def _hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def _find_email_by_token(self, token):
        for email, data in users_db.items():
            if data["reset_token"] == token and data["token_expiry"] > datetime.now():
                return email
        return None

    def _send_email(self, email, token):
        msg = MIMEText(f"Use this token to reset your password: {token}")
        msg['Subject'] = 'Password Reset Request'
        msg['From'] = 'no-reply@example.com'
        msg['To'] = email

        try:
            with smtplib.SMTP('localhost') as server:
                server.send_message(msg)
        except Exception as e:
            print(f"Failed to send email: {e}")

# Example usage:
# service = PasswordResetService()
# print(service.request_reset("user@example.com"))
# print(service.confirm_reset("some_token", "new_password"))