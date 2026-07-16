class RateLimitedLoginTracker {
    private failedAttempts: Map<string, { count: number, lastAttempt: number }>;
    private lockDuration: number;
    private maxAttempts: number;
    private timeWindow: number;

    constructor(maxAttempts: number = 5, timeWindow: number = 300000, lockDuration: number = 600000) {
        this.failedAttempts = new Map();
        this.maxAttempts = maxAttempts;
        this.timeWindow = timeWindow;
        this.lockDuration = lockDuration;
    }

    record_failure(identity: string): void {
        const currentTime = Date.now();
        const attempt = this.failedAttempts.get(identity);

        if (attempt) {
            if (currentTime - attempt.lastAttempt > this.timeWindow) {
                this.failedAttempts.set(identity, { count: 1, lastAttempt: currentTime });
            } else {
                attempt.count += 1;
                attempt.lastAttempt = currentTime;
                if (attempt.count >= this.maxAttempts) {
                    attempt.lastAttempt = currentTime + this.lockDuration;
                }
            }
        } else {
            this.failedAttempts.set(identity, { count: 1, lastAttempt: currentTime });
        }
    }

    is_locked(identity: string): boolean {
        const currentTime = Date.now();
        const attempt = this.failedAttempts.get(identity);

        if (attempt) {
            if (attempt.count >= this.maxAttempts && currentTime < attempt.lastAttempt) {
                return true;
            }
            if (currentTime - attempt.lastAttempt > this.timeWindow) {
                this.failedAttempts.delete(identity);
            }
        }
        return false;
    }
}

// Example usage:
const tracker = new RateLimitedLoginTracker();
tracker.record_failure("192.168.1.1");
console.log(tracker.is_locked("192.168.1.1")); // false