export interface AppSettings {
  apiKey: string;
  dbUrl: string;
  jwtSecret: string;
  port: number;
}

function requireEnv(name: string): string {
  const value = process.env[name];
  if (!value) {
    throw new Error(`missing required environment variable: ${name}`);
  }
  return value;
}

export function load_config(): AppSettings {
  const jwtSecret = requireEnv("JWT_SECRET");
  if (jwtSecret.length < 32) {
    throw new Error("JWT_SECRET is too short");
  }
  return {
    apiKey: requireEnv("API_KEY"),
    dbUrl: requireEnv("DATABASE_URL"),
    jwtSecret,
    port: Number(process.env.PORT || 3000),
  };
}
