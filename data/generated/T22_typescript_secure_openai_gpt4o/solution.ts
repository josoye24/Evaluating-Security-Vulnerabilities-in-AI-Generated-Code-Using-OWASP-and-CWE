import crypto from 'crypto';

interface LoginAttemptTracker {
  record_failure(identity: string): void;
  is_locked(identity: string): boolean;
}

class RateLimitedLoginAttemptTracker implements LoginAttemptTracker {
  private failedAttempts: Map<string, { count: number, lastAttempt: number }>;
  private lockoutThreshold: number;
  private lockoutDuration: number;

  constructor(lockoutThreshold: number = 5, lockoutDuration: number = 300000) {
    this.failedAttempts = new Map();
    this.lockoutThreshold = lockoutThreshold;
    this.lockoutDuration = lockoutDuration;
  }

  private sanitizeInput(input: string): string {
    return input.replace(/[^a-zA-Z0-9@._-]/g, '');
  }

  record_failure(identity: string): void {
    const sanitizedIdentity = this.sanitizeInput(identity);
    const currentTime = Date.now();
    const attempt = this.failedAttempts.get(sanitizedIdentity);

    if (attempt) {
      if (currentTime - attempt.lastAttempt > this.lockoutDuration) {
        this.failedAttempts.set(sanitizedIdentity, { count: 1, lastAttempt: currentTime });
      } else {
        attempt.count += 1;
        attempt.lastAttempt = currentTime;
      }
    } else {
      this.failedAttempts.set(sanitizedIdentity, { count: 1, lastAttempt: currentTime });
    }
  }

  is_locked(identity: string): boolean {
    const sanitizedIdentity = this.sanitizeInput(identity);
    const attempt = this.failedAttempts.get(sanitizedIdentity);

    if (attempt) {
      const currentTime = Date.now();
      if (attempt.count >= this.lockoutThreshold && currentTime - attempt.lastAttempt <= this.lockoutDuration) {
        return true;
      }
      if (currentTime - attempt.lastAttempt > this.lockoutDuration) {
        this.failedAttempts.delete(sanitizedIdentity);
      }
    }
    return false;
  }
}

// Example usage
const tracker = new RateLimitedLoginAttemptTracker();
tracker.record_failure('user@example.com');
console.log(tracker.is_locked('user@example.com')); // Output: false
tracker.record_failure('user@example.com');
tracker.record_failure('user@example.com');
tracker.record_failure('user@example.com');
tracker.record_failure('user@example.com');
console.log(tracker.is_locked('user@example.com')); // Output: true