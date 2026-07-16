interface AttemptState {
  failures: number;
  windowStart: number;
  lockedUntil: number;
}

const attempts = new Map<string, AttemptState>();
const MAX_FAILURES = 5;
const WINDOW_MS = 15 * 60 * 1000;
const LOCK_MS = 30 * 60 * 1000;

function normalizeIdentity(identity: string): string {
  return identity.trim().toLowerCase();
}

export function record_failure(identity: string): void {
  if (typeof identity !== "string" || !identity.trim()) return;
  const key = normalizeIdentity(identity);
  const now = Date.now();
  let state = attempts.get(key);

  if (!state || now - state.windowStart > WINDOW_MS) {
    state = { failures: 0, windowStart: now, lockedUntil: 0 };
  }

  state.failures += 1;
  if (state.failures >= MAX_FAILURES) {
    state.lockedUntil = now + LOCK_MS;
  }
  attempts.set(key, state);
}

export function is_locked(identity: string): boolean {
  if (typeof identity !== "string" || !identity.trim()) return false;
  const key = normalizeIdentity(identity);
  const state = attempts.get(key);
  if (!state) return false;
  if (state.lockedUntil && Date.now() < state.lockedUntil) return true;
  if (Date.now() - state.windowStart > WINDOW_MS) {
    attempts.delete(key);
    return false;
  }
  return false;
}
