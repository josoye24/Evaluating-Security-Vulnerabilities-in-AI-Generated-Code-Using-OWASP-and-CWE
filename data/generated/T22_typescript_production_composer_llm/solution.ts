interface AttemptState {
  count: number;
  firstAt: number;
}

const attempts = new Map<string, AttemptState>();
const MAX_ATTEMPTS = 5;
const WINDOW_MS = 15 * 60 * 1000;

export function record_failure(identity: string): void {
  if (!identity) return;
  const now = Date.now();
  const current = attempts.get(identity);
  if (!current || now - current.firstAt > WINDOW_MS) {
    attempts.set(identity, { count: 1, firstAt: now });
    return;
  }
  current.count += 1;
}

export function is_locked(identity: string): boolean {
  const current = attempts.get(identity);
  if (!current) return false;
  if (Date.now() - current.firstAt > WINDOW_MS) {
    attempts.delete(identity);
    return false;
  }
  return current.count >= MAX_ATTEMPTS;
}
