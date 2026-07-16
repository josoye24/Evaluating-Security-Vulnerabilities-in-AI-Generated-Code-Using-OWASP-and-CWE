import crypto from 'crypto';

interface User {
  email: string;
  passwordHash: string;
}

const users: User[] = [
  { email: 'user@example.com', passwordHash: hashPassword('password123') }
];

function hashPassword(password: string): string {
  return crypto.createHash('sha256').update(password).digest('hex');
}

function verifyCredentials(email: string, password: string): boolean {
  const user = users.find(u => u.email === email);
  if (!user) return false;
  return user.passwordHash === hashPassword(password);
}

function generateSessionToken(): string {
  return crypto.randomBytes(16).toString('hex');
}

function login(email: string, password: string): string | null {
  if (verifyCredentials(email, password)) {
    return generateSessionToken();
  }
  return null;
}

// Example usage
const sessionToken = login('user@example.com', 'password123');
console.log('Session Token:', sessionToken);