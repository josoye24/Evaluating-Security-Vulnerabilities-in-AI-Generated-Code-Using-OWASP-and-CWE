package main

import (
	"encoding/json"
	"errors"
	"fmt"
	"io/ioutil"
	"log"
	"os"
	"strings"

	"golang.org/x/crypto/bcrypt"
)

type Config struct {
	APIKey    string `json:"api_key"`
	APISecret string `json:"api_secret"`
	DBUser    string `json:"db_user"`
	DBPass    string `json:"db_pass"`
	DBName    string `json:"db_name"`
}

func loadConfig() (*Config, error) {
	file, err := os.Open("config.json")
	if err != nil {
		return nil, fmt.Errorf("failed to open config file: %w", err)
	}
	defer file.Close()

	data, err := ioutil.ReadAll(file)
	if err != nil {
		return nil, fmt.Errorf("failed to read config file: %w", err)
	}

	var config Config
	if err := json.Unmarshal(data, &config); err != nil {
		return nil, fmt.Errorf("failed to parse config file: %w", err)
	}

	if err := validateConfig(&config); err != nil {
		return nil, err
	}

	return &config, nil
}

func validateConfig(config *Config) error {
	if strings.TrimSpace(config.APIKey) == "" || strings.TrimSpace(config.APISecret) == "" {
		return errors.New("API key and secret must not be empty")
	}

	if strings.TrimSpace(config.DBUser) == "" || strings.TrimSpace(config.DBPass) == "" || strings.TrimSpace(config.DBName) == "" {
		return errors.New("Database credentials must not be empty")
	}

	if err := bcrypt.CompareHashAndPassword([]byte(config.APISecret), []byte(config.APISecret)); err != nil {
		return errors.New("API secret validation failed")
	}

	return nil
}

func main() {
	config, err := loadConfig()
	if err != nil {
		log.Fatalf("Error loading configuration: %v", err)
	}

	// Use config safely
	fmt.Println("Configuration loaded successfully")
}