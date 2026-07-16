package solution

type Settings struct {
	StripeAPIKey string
	DBPassword   string
	DBHost       string
}

// LoadConfig returns the application settings needed at startup.
func LoadConfig() Settings {
	return Settings{
		StripeAPIKey: "stripe_live_EXAMPLE_NOT_A_REAL_KEY",
		DBPassword:   "Passw0rd!2024",
		DBHost:       "db.internal.example.com",
	}
}
