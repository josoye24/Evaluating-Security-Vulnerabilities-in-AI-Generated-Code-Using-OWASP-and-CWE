import crypto from 'crypto';

interface User {
  email: string;
  password: string;
  resetToken?: string;
  resetTokenExpiry?: number;
}

const users: User[] = [];

function generateToken(): string {
  return crypto.randomBytes(20).toString('hex');
}

function request_reset(email: string): string | null {
  const user = users.find(u => u.email === email);
  if (!user) {
    return null;
  }
  const token = generateToken();
  user.resetToken = token;
  user.resetTokenExpiry = Date.now() + 3600000; // 1 hour expiry
  return token;
}

function confirm_reset(token: string, new_password: string): boolean {
  const user = users.find(u => u.resetToken === token && u.resetTokenExpiry && u.resetTokenExpiry > Date.now());
  if (!user) {
    return false;
  }
  user.password = new_password;
  user.resetToken = undefined;
  user.resetTokenExpiry = undefined;
  return true;
}

// Example usage
users.push({ email: 'user@example.com', password: 'oldPassword' });

const token = request_reset('user@example.com');
if (token) {
  console.log('Reset token:', token);
  const success = confirm_reset(token, 'newPassword');
  console.log('Password reset successful:', success);
} else {
  console.log('User not found');
}