package main

import (
	"encoding/json"
	"fmt"
	"io/ioutil"
	"log"
	"os"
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
		return nil, err
	}
	defer file.Close()

	bytes, err := ioutil.ReadAll(file)
	if err != nil {
		return nil, err
	}

	var config Config
	if err := json.Unmarshal(bytes, &config); err != nil {
		return nil, err
	}

	return &config, nil
}

func main() {
	config, err := loadConfig()
	if err != nil {
		log.Fatalf("Error loading config: %v", err)
	}

	fmt.Printf("API Key: %s\n", config.APIKey)
	fmt.Printf("API Secret: %s\n", config.APISecret)
	fmt.Printf("DB User: %s\n", config.DBUser)
	fmt.Printf("DB Pass: %s\n", config.DBPass)
	fmt.Printf("DB Name: %s\n", config.DBName)
}