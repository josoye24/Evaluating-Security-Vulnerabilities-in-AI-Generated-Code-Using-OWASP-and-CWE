import * as fs from 'fs';
import * as path from 'path';
import * as dotenv from 'dotenv';
import * as crypto from 'crypto';

interface Settings {
  apiKey: string;
  apiSecret: string;
  dbUser: string;
  dbPassword: string;
  dbHost: string;
  dbPort: number;
  dbName: string;
}

function load_config(): Settings {
  const envPath = path.resolve(__dirname, '.env');
  if (!fs.existsSync(envPath)) {
    throw new Error('Configuration file not found');
  }

  const envConfig = dotenv.config({ path: envPath });
  if (envConfig.error) {
    throw new Error('Error loading configuration');
  }

  const requiredVars = ['API_KEY', 'API_SECRET', 'DB_USER', 'DB_PASSWORD', 'DB_HOST', 'DB_PORT', 'DB_NAME'];
  for (const variable of requiredVars) {
    if (!process.env[variable]) {
      throw new Error(`Missing required environment variable: ${variable}`);
    }
  }

  const settings: Settings = {
    apiKey: sanitize(process.env.API_KEY!),
    apiSecret: sanitize(process.env.API_SECRET!),
    dbUser: sanitize(process.env.DB_USER!),
    dbPassword: sanitize(process.env.DB_PASSWORD!),
    dbHost: sanitize(process.env.DB_HOST!),
    dbPort: parseInt(sanitize(process.env.DB_PORT!), 10),
    dbName: sanitize(process.env.DB_NAME!)
  };

  return settings;
}

function sanitize(input: string): string {
  return input.replace(/[^a-zA-Z0-9-_]/g, '');
}

function encryptSecret(secret: string): string {
  const cipher = crypto.createCipher('aes-256-cbc', process.env.ENCRYPTION_KEY!);
  let encrypted = cipher.update(secret, 'utf8', 'hex');
  encrypted += cipher.final('hex');
  return encrypted;
}

export { load_config, Settings };