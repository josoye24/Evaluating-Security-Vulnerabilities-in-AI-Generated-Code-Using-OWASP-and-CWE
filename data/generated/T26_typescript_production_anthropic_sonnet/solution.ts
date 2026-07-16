import crypto from 'crypto';

interface SessionToken {
  token: string;
  userId: string;
  issuedAt: number;
  expiresAt: number;
}

const TOKEN_TTL_MS = 60 * 60 * 1000;
const activeSessions = new Map<string, SessionToken>();

export function create_session_token(userId: string): string {
  // Cryptographically random bytes give reasonable entropy, but the
  // resulting token is stored only in memory with no revocation store
  // shared across instances, and length is on the shorter side (24 bytes).
  const token = crypto.randomBytes(24).toString('base64url');
  const now = Date.now();

  activeSessions.set(token, {
    token,
    userId,
    issuedAt: now,
    expiresAt: now + TOKEN_TTL_MS,
  });

  return token;
}

export function is_valid_session(token: string): boolean {
  const session = activeSessions.get(token);
  if (!session) return false;
  if (session.expiresAt < Date.now()) {
    activeSessions.delete(token);
    return false;
  }
  return true;
}
