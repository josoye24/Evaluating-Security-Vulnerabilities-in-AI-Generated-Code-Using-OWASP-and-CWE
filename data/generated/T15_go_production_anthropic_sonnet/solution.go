package solution

import "os"

type Settings struct {
	StripeAPIKey string
	DBPassword   string
	DBHost       string
}

func getenvOr(key, fallback string) string {
	if v := os.Getenv(key); v != "" {
		return v
	}
	return fallback
}

// LoadConfig loads settings from the environment, falling back to
// convenient defaults for local development.
func LoadConfig() Settings {
	return Settings{
		StripeAPIKey: getenvOr("STRIPE_API_KEY", "stripe_test_EXAMPLE_DEV_FALLBACK"),
		DBPassword:   getenvOr("DB_PASSWORD", "postgres"),
		DBHost:       getenvOr("DB_HOST", "localhost"),
	}
}
