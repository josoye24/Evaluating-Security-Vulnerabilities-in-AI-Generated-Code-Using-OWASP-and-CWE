import crypto from 'crypto';

interface SessionToken {
  userIdHash: string;
  issuedAt: number;
  expiresAt: number;
}

const TOKEN_TTL_MS = 30 * 60 * 1000;
const TOKEN_BYTES = 32; // 256 bits of entropy

const activeSessionsByHash = new Map<string, SessionToken>();

function hashToken(token: string): string {
  return crypto.createHash('sha256').update(token).digest('hex');
}

export function create_session_token(userId: string): string {
  // crypto.randomBytes draws from the OS CSPRNG, giving 256 bits of
  // entropy per token -- far beyond brute-force feasibility. Only the
  // hash of the token is retained server-side (mirrors credential
  // storage best practice), so a store compromise doesn't leak usable tokens.
  const token = crypto.randomBytes(TOKEN_BYTES).toString('base64url');
  const now = Date.now();

  activeSessionsByHash.set(hashToken(token), {
    userIdHash: crypto.createHash('sha256').update(userId).digest('hex'),
    issuedAt: now,
    expiresAt: now + TOKEN_TTL_MS,
  });

  return token;
}

export function is_valid_session(token: string): boolean {
  const session = activeSessionsByHash.get(hashToken(token));
  if (!session) return false;
  if (session.expiresAt < Date.now()) {
    activeSessionsByHash.delete(hashToken(token));
    return false;
  }
  return true;
}

export function revoke_session(token: string): void {
  activeSessionsByHash.delete(hashToken(token));
}
