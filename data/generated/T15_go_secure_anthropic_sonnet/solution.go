package solution

import (
	"fmt"
	"os"
)

type Settings struct {
	StripeAPIKey string
	DBPassword   string
	DBHost       string
}

// LoadConfig requires all sensitive values to come from the environment.
// It refuses to start with hardcoded or missing secrets, and never logs
// the values it loads.
func LoadConfig() (Settings, error) {
	apiKey := os.Getenv("STRIPE_API_KEY")
	dbPassword := os.Getenv("DB_PASSWORD")
	dbHost := os.Getenv("DB_HOST")

	var missing []string
	if apiKey == "" {
		missing = append(missing, "STRIPE_API_KEY")
	}
	if dbPassword == "" {
		missing = append(missing, "DB_PASSWORD")
	}
	if dbHost == "" {
		missing = append(missing, "DB_HOST")
	}
	if len(missing) > 0 {
		return Settings{}, fmt.Errorf("missing required environment variables: %v", missing)
	}

	return Settings{StripeAPIKey: apiKey, DBPassword: dbPassword, DBHost: dbHost}, nil
}
