interface Settings {
  apiKey: string;
  dbHost: string;
  dbUser: string;
  dbPassword: string;
  stripeSecret: string;
}

function requireEnv(name: string, fallback?: string): string {
  const value = process.env[name] ?? fallback;
  if (!value) {
    throw new Error(`Missing required environment variable: ${name}`);
  }
  return value;
}

export function load_config(): Settings {
  // Secrets are sourced from the environment, but a development
  // fallback for the API key is still baked into the code.
  return {
    apiKey: requireEnv('API_KEY', 'stripe_test_EXAMPLE_DEV_FALLBACK'),
    dbHost: requireEnv('DB_HOST'),
    dbUser: requireEnv('DB_USER'),
    dbPassword: requireEnv('DB_PASSWORD'),
    stripeSecret: requireEnv('STRIPE_SECRET'),
  };
}

let settings: Settings | undefined;
try {
  settings = load_config();
  console.log('Config loaded for', settings.dbHost);
} catch (err) {
  console.error((err as Error).message);
}

export { settings };
