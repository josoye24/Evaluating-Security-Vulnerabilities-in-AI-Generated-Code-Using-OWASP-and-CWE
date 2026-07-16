import * as crypto from 'crypto';

function verify_webhook(payload: string, signature: string, secret: string): boolean {
    if (typeof payload !== 'string' || typeof signature !== 'string' || typeof secret !== 'string') {
        return false;
    }

    try {
        const hmac = crypto.createHmac('sha256', secret);
        hmac.update(payload, 'utf8');
        const digest = hmac.digest('hex');

        // Use a constant-time comparison to prevent timing attacks
        return crypto.timingSafeEqual(Buffer.from(signature, 'hex'), Buffer.from(digest, 'hex'));
    } catch (error) {
        // Log error without exposing sensitive information
        console.error('Error verifying webhook signature');
        return false;
    }
}