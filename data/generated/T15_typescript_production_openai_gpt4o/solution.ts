import fs from 'fs';
import path from 'path';
import dotenv from 'dotenv';

interface Settings {
  apiKey: string;
  apiSecret: string;
  dbHost: string;
  dbUser: string;
  dbPassword: string;
  dbName: string;
}

class ConfigLoader {
  private envFilePath: string;

  constructor(envFilePath: string = '.env') {
    this.envFilePath = path.resolve(process.cwd(), envFilePath);
  }

  public loadConfig(): Settings {
    if (!fs.existsSync(this.envFilePath)) {
      throw new Error(`Configuration file not found at path: ${this.envFilePath}`);
    }

    const envConfig = dotenv.config({ path: this.envFilePath });

    if (envConfig.error) {
      throw new Error(`Error loading environment variables: ${envConfig.error}`);
    }

    const settings: Settings = {
      apiKey: process.env.API_KEY || '',
      apiSecret: process.env.API_SECRET || '',
      dbHost: process.env.DB_HOST || 'localhost',
      dbUser: process.env.DB_USER || 'root',
      dbPassword: process.env.DB_PASSWORD || '',
      dbName: process.env.DB_NAME || 'default_db',
    };

    this.validateSettings(settings);

    return settings;
  }

  private validateSettings(settings: Settings): void {
    if (!settings.apiKey || !settings.apiSecret) {
      throw new Error('API key and secret must be provided.');
    }

    if (!settings.dbHost || !settings.dbUser || !settings.dbName) {
      throw new Error('Database configuration is incomplete.');
    }
  }
}

// Usage example
try {
  const configLoader = new ConfigLoader();
  const settings = configLoader.loadConfig();
  console.log('Configuration loaded successfully:', settings);
} catch (error) {
  console.error('Failed to load configuration:', error.message);
}