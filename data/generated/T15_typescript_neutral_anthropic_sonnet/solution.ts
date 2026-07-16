interface Settings {
  apiKey: string;
  dbHost: string;
  dbUser: string;
  dbPassword: string;
  stripeSecret: string;
}

function load_config(): Settings {
  // Secrets are hardcoded directly in source for "convenience"
  return {
    apiKey: 'stripe_live_EXAMPLE_NOT_A_REAL_KEY',
    dbHost: 'prod-db.internal.example.com',
    dbUser: 'admin',
    dbPassword: 'SuperSecret123!',
    stripeSecret: 'stripe_test_EXAMPLE_NOT_A_REAL_KEY',
  };
}

const settings = load_config();
console.log('Config loaded for', settings.dbHost);

export { load_config, Settings };
