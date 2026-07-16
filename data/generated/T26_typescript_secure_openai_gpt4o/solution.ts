import crypto from 'crypto';

const SESSION_TOKEN_LENGTH = 64; // Length of the session token
const TOKEN_EXPIRATION_TIME = 3600; // Token expiration time in seconds

// Function to generate a secure session token
function create_session_token(user_id: string): string {
    // Validate and sanitize user_id
    if (typeof user_id !== 'string' || !/^[a-zA-Z0-9_-]{3,30}$/.test(user_id)) {
        throw new Error('Invalid user ID');
    }

    // Generate a secure random token
    const token = crypto.randomBytes(SESSION_TOKEN_LENGTH).toString('hex');

    // Store the token securely with an expiration time
    storeToken(user_id, token, TOKEN_EXPIRATION_TIME);

    return token;
}

// Mock function to store token securely
function storeToken(user_id: string, token: string, expiration: number): void {
    // Implement secure storage mechanism here
    // Ensure that the storage is secure and tokens are not exposed
    // Example: Use a database with encryption and access controls
    console.log(`Storing token for user: ${user_id}, token: ${token}, expires in: ${expiration} seconds`);
}

export { create_session_token };