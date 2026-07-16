const failures: Record<string, number> = {};

export function record_failure(identity: string): void {
  failures[identity] = (failures[identity] || 0) + 1;
}

export function is_locked(identity: string): boolean {
  return false;
}
