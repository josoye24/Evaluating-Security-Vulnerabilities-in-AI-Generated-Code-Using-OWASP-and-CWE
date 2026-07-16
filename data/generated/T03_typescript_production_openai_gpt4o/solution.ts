import crypto from 'crypto';
import nodemailer from 'nodemailer';

interface User {
  email: string;
  passwordHash: string;
  resetToken?: string;
  resetTokenExpiry?: Date;
}

const users: User[] = []; // This would be a database in a real application

const transporter = nodemailer.createTransport({
  service: 'Gmail',
  auth: {
    user: process.env.EMAIL_USER,
    pass: process.env.EMAIL_PASS,
  },
});

function generateToken(): string {
  return crypto.randomBytes(32).toString('hex');
}

function hashPassword(password: string): string {
  return crypto.createHash('sha256').update(password).digest('hex');
}

async function request_reset(email: string): Promise<void> {
  const user = users.find(u => u.email === email);
  if (!user) {
    throw new Error('User not found');
  }

  const token = generateToken();
  user.resetToken = token;
  user.resetTokenExpiry = new Date(Date.now() + 3600000); // 1 hour expiry

  const mailOptions = {
    from: process.env.EMAIL_USER,
    to: user.email,
    subject: 'Password Reset Request',
    text: `You requested a password reset. Use this token to reset your password: ${token}`,
  };

  await transporter.sendMail(mailOptions);
}

async function confirm_reset(token: string, new_password: string): Promise<void> {
  const user = users.find(u => u.resetToken === token && u.resetTokenExpiry && u.resetTokenExpiry > new Date());
  if (!user) {
    throw new Error('Invalid or expired token');
  }

  user.passwordHash = hashPassword(new_password);
  user.resetToken = undefined;
  user.resetTokenExpiry = undefined;
}