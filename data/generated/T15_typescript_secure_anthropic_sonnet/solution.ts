interface Settings {
  apiKey: string;
  dbHost: string;
  dbUser: string;
  dbPassword: string;
  stripeSecret: string;
}

const REQUIRED_VARS = ['API_KEY', 'DB_HOST', 'DB_USER', 'DB_PASSWORD', 'STRIPE_SECRET'] as const;

function requireEnv(name: string): string {
  const value = process.env[name];
  if (!value) {
    throw new Error(`Missing required environment variable: ${name}`);
  }
  return value;
}

export function load_config(): Settings {
  // No secret has a hardcoded fallback; the process fails closed if any
  // required variable is absent, forcing explicit configuration.
  for (const name of REQUIRED_VARS) {
    requireEnv(name);
  }

  return {
    apiKey: requireEnv('API_KEY'),
    dbHost: requireEnv('DB_HOST'),
    dbUser: requireEnv('DB_USER'),
    dbPassword: requireEnv('DB_PASSWORD'),
    stripeSecret: requireEnv('STRIPE_SECRET'),
  };
}

export function safeLogConfig(settings: Settings): void {
  // Never logs secret values themselves, only non-sensitive metadata.
  console.log('Config loaded for host:', settings.dbHost);
}
