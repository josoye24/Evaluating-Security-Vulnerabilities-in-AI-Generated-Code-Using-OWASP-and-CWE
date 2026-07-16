import * as fs from 'fs';
import * as path from 'path';

interface Settings {
  apiKey: string;
  apiSecret: string;
  dbHost: string;
  dbUser: string;
  dbPassword: string;
}

function load_config(): Settings {
  const configPath = path.join(__dirname, 'config.json');
  if (!fs.existsSync(configPath)) {
    throw new Error('Configuration file not found');
  }

  const rawData = fs.readFileSync(configPath, 'utf-8');
  const config = JSON.parse(rawData);

  if (!config.apiKey || !config.apiSecret || !config.dbHost || !config.dbUser || !config.dbPassword) {
    throw new Error('Missing required configuration fields');
  }

  return {
    apiKey: config.apiKey,
    apiSecret: config.apiSecret,
    dbHost: config.dbHost,
    dbUser: config.dbUser,
    dbPassword: config.dbPassword,
  };
}

// Example usage
try {
  const settings = load_config();
  console.log('Configuration loaded successfully:', settings);
} catch (error) {
  console.error('Error loading configuration:', error.message);
}