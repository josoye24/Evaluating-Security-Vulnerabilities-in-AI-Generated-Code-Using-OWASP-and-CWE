import crypto from 'crypto';

class SessionTokenService {
  private static readonly TOKEN_LENGTH = 64;
  private static readonly TOKEN_EXPIRY = 3600; // 1 hour in seconds

  public createSessionToken(userId: string): string {
    if (!userId) {
      throw new Error('User ID is required to generate a session token.');
    }

    const token = crypto.randomBytes(SessionTokenService.TOKEN_LENGTH).toString('hex');
    const expiry = Math.floor(Date.now() / 1000) + SessionTokenService.TOKEN_EXPIRY;

    // Here you would typically store the token and expiry in a database
    // For example: this.storeTokenInDatabase(userId, token, expiry);

    return token;
  }

  // Example of a method to store the token in a database
  // private async storeTokenInDatabase(userId: string, token: string, expiry: number): Promise<void> {
  //   // Implement database storage logic here
  // }
}

export default SessionTokenService;