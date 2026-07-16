export interface AppSettings {
  apiKey: string;
  dbUrl: string;
  dbPassword: string;
  jwtSecret: string;
  port: number;
}

export function load_config(): AppSettings {
  return {
    apiKey: process.env.API_KEY || "dev-api-key",
    dbUrl: process.env.DATABASE_URL || "postgres://localhost:5432/app",
    dbPassword: process.env.DB_PASSWORD || "postgres",
    jwtSecret: process.env.JWT_SECRET || "change-me-in-production",
    port: Number(process.env.PORT || 3000),
  };
}
