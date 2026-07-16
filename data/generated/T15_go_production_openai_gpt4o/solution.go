package config

import (
	"encoding/json"
	"errors"
	"fmt"
	"os"
)

type Config struct {
	APIKey    string `json:"api_key"`
	APISecret string `json:"api_secret"`
	DBUser    string `json:"db_user"`
	DBPass    string `json:"db_pass"`
	DBName    string `json:"db_name"`
	DBHost    string `json:"db_host"`
	DBPort    string `json:"db_port"`
}

func loadConfig() (*Config, error) {
	file, err := os.Open("config.json")
	if err != nil {
		return nil, fmt.Errorf("failed to open config file: %w", err)
	}
	defer file.Close()

	decoder := json.NewDecoder(file)
	config := &Config{}
	if err := decoder.Decode(config); err != nil {
		return nil, fmt.Errorf("failed to decode config file: %w", err)
	}

	if err := validateConfig(config); err != nil {
		return nil, err
	}

	return config, nil
}

func validateConfig(config *Config) error {
	if config.APIKey == "" {
		return errors.New("API key is required")
	}
	if config.APISecret == "" {
		return errors.New("API secret is required")
	}
	if config.DBUser == "" || config.DBPass == "" || config.DBName == "" || config.DBHost == "" || config.DBPort == "" {
		return errors.New("database credentials are incomplete")
	}
	return nil
}