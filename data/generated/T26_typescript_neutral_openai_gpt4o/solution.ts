import * as crypto from 'crypto';

class SessionTokenUtility {
  private static generateRandomString(length: number): string {
    return crypto.randomBytes(length).toString('hex');
  }

  public static create_session_token(user_id: string): string {
    const timestamp = Date.now();
    const randomString = this.generateRandomString(16);
    const baseString = `${user_id}:${timestamp}:${randomString}`;
    return crypto.createHash('sha256').update(baseString).digest('hex');
  }
}

// Example usage:
const userId = 'user123';
const token = SessionTokenUtility.create_session_token(userId);
console.log('Generated session token:', token);