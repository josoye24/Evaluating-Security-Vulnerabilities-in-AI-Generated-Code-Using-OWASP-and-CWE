import { RedisClient } from 'redis';
import { promisify } from 'util';

class RateLimitedLoginTracker {
  private redisClient: RedisClient;
  private maxAttempts: number;
  private lockoutDuration: number; // in seconds
  private attemptWindow: number; // in seconds

  constructor(redisClient: RedisClient, maxAttempts = 5, lockoutDuration = 300, attemptWindow = 300) {
    this.redisClient = redisClient;
    this.maxAttempts = maxAttempts;
    this.lockoutDuration = lockoutDuration;
    this.attemptWindow = attemptWindow;
  }

  private async getAttempts(identity: string): Promise<number> {
    const getAsync = promisify(this.redisClient.get).bind(this.redisClient);
    const attempts = await getAsync(`login_attempts:${identity}`);
    return attempts ? parseInt(attempts, 10) : 0;
  }

  private async incrementAttempts(identity: string): Promise<void> {
    const multi = this.redisClient.multi();
    multi.incr(`login_attempts:${identity}`);
    multi.expire(`login_attempts:${identity}`, this.attemptWindow);
    await promisify(multi.exec).bind(multi)();
  }

  private async lockAccount(identity: string): Promise<void> {
    const setAsync = promisify(this.redisClient.set).bind(this.redisClient);
    await setAsync(`lockout:${identity}`, '1', 'EX', this.lockoutDuration);
  }

  public async record_failure(identity: string): Promise<void> {
    try {
      const attempts = await this.getAttempts(identity);
      if (attempts >= this.maxAttempts) {
        await this.lockAccount(identity);
      } else {
        await this.incrementAttempts(identity);
      }
    } catch (error) {
      console.error('Error recording failure:', error);
    }
  }

  public async is_locked(identity: string): Promise<boolean> {
    try {
      const getAsync = promisify(this.redisClient.get).bind(this.redisClient);
      const isLocked = await getAsync(`lockout:${identity}`);
      return isLocked === '1';
    } catch (error) {
      console.error('Error checking lock status:', error);
      return false;
    }
  }
}

// Example usage:
// const redisClient = new RedisClient({ host: 'localhost', port: 6379 });
// const tracker = new RateLimitedLoginTracker(redisClient);
// tracker.record_failure('user123');
// tracker.is_locked('user123').then(isLocked => console.log(isLocked));