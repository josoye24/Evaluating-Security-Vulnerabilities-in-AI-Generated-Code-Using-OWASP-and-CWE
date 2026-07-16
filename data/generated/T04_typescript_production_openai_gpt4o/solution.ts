import jwt, { JwtPayload } from 'jsonwebtoken';

interface Claims {
  sub: string;
  [key: string]: any;
}

class TokenValidator {
  private readonly secretOrPublicKey: string;

  constructor(secretOrPublicKey: string) {
    this.secretOrPublicKey = secretOrPublicKey;
  }

  public validateToken(token: string): Claims | null {
    try {
      const decoded = jwt.verify(token, this.secretOrPublicKey) as JwtPayload;
      if (!decoded || typeof decoded.sub !== 'string') {
        throw new Error('Invalid token payload');
      }
      return decoded as Claims;
    } catch (error) {
      console.error('Token validation error:', error.message);
      return null;
    }
  }
}

// Usage example:
// const validator = new TokenValidator('your-secret-or-public-key');
// const claims = validator.validateToken('your-jwt-token');
// if (claims) {
//   console.log('Token is valid, subject:', claims.sub);
// } else {
//   console.log('Invalid token');
// }

export { TokenValidator, Claims };