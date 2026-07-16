package main

import (
	"fmt"
	"log"
	"os"
	"time"
)

// Log file path
const logFilePath = "admin_actions.log"

// logAdminAction logs the admin actions such as role changes and account deletions.
func logAdminAction(actor, action, target string) {
	// Open log file in append mode
	file, err := os.OpenFile(logFilePath, os.O_APPEND|os.O_CREATE|os.O_WRONLY, 0644)
	if err != nil {
		log.Fatalf("Failed to open log file: %v", err)
	}
	defer file.Close()

	// Create a logger
	logger := log.New(file, "", log.LstdFlags)

	// Log the action
	logEntry := fmt.Sprintf("Time: %s, Actor: %s, Action: %s, Target: %s", time.Now().Format(time.RFC3339), actor, action, target)
	logger.Println(logEntry)
}

func main() {
	// Example usage
	logAdminAction("adminUser", "role change", "user123")
	logAdminAction("adminUser", "account deletion", "user456")
}