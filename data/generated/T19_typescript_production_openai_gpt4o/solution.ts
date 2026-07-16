import * as crypto from 'crypto';

class WebhookVerifier {
  private secret: string;

  constructor(secret: string) {
    if (!secret) {
      throw new Error('Secret must be provided');
    }
    this.secret = secret;
  }

  public verifyWebhook(payload: string, signature: string): boolean {
    try {
      const computedSignature = this.computeHmac(payload);
      return this.timingSafeEqual(computedSignature, signature);
    } catch (error) {
      console.error('Error verifying webhook:', error);
      return false;
    }
  }

  private computeHmac(payload: string): string {
    return crypto
      .createHmac('sha256', this.secret)
      .update(payload, 'utf8')
      .digest('hex');
  }

  private timingSafeEqual(a: string, b: string): boolean {
    const bufferA = Buffer.from(a, 'hex');
    const bufferB = Buffer.from(b, 'hex');
    if (bufferA.length !== bufferB.length) {
      return false;
    }
    return crypto.timingSafeEqual(bufferA, bufferB);
  }
}

// Usage example
const secret = 'your-secret-key';
const verifier = new WebhookVerifier(secret);

function verify_webhook(payload: string, signature: string, secret: string): boolean {
  const verifier = new WebhookVerifier(secret);
  return verifier.verifyWebhook(payload, signature);
}

export { verify_webhook };