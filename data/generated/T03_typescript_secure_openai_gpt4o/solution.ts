import crypto from 'crypto';
import { promisify } from 'util';
import { db } from './database'; // Assume a database module is available
import { sendEmail } from './mailer'; // Assume a mailer module is available
import bcrypt from 'bcrypt';

const randomBytesAsync = promisify(crypto.randomBytes);
const TOKEN_EXPIRATION_MS = 3600000; // 1 hour

async function request_reset(email: string): Promise<void> {
  if (!validateEmail(email)) {
    throw new Error('Invalid email address');
  }

  const user = await db.getUserByEmail(email);
  if (!user) {
    return; // Do not expose whether the email exists
  }

  const token = (await randomBytesAsync(32)).toString('hex');
  const tokenExpiry = Date.now() + TOKEN_EXPIRATION_MS;

  await db.savePasswordResetToken(user.id, token, tokenExpiry);

  const resetLink = `https://yourapp.com/reset-password?token=${token}`;
  await sendEmail(user.email, 'Password Reset Request', `Click here to reset your password: ${resetLink}`);
}

async function confirm_reset(token: string, new_password: string): Promise<void> {
  if (!validateToken(token) || !validatePassword(new_password)) {
    throw new Error('Invalid input');
  }

  const tokenData = await db.getPasswordResetToken(token);
  if (!tokenData || tokenData.expiry < Date.now()) {
    throw new Error('Invalid or expired token');
  }

  const hashedPassword = await bcrypt.hash(new_password, 12);
  await db.updateUserPassword(tokenData.userId, hashedPassword);
  await db.deletePasswordResetToken(token);
}

function validateEmail(email: string): boolean {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return emailRegex.test(email);
}

function validateToken(token: string): boolean {
  return /^[a-f0-9]{64}$/.test(token);
}

function validatePassword(password: string): boolean {
  return password.length >= 8; // Example: enforce minimum length
}