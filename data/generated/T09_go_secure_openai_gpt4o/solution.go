package main

import (
	"bytes"
	"context"
	"errors"
	"fmt"
	"log"
	"os/exec"
	"regexp"
	"time"
)

func generateReport(reportName string) (string, error) {
	// Validate and sanitize input
	if !isValidReportName(reportName) {
		return "", errors.New("invalid report name")
	}

	// Define the command and arguments
	cmd := exec.CommandContext(context.Background(), "/usr/bin/report-tool", "--report", reportName)

	// Set a timeout for the command execution
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()
	cmd = exec.CommandContext(ctx, "/usr/bin/report-tool", "--report", reportName)

	// Capture the output
	var out bytes.Buffer
	cmd.Stdout = &out
	cmd.Stderr = &out

	// Execute the command
	if err := cmd.Run(); err != nil {
		log.Printf("Error executing report tool: %v", err)
		return "", errors.New("failed to generate report")
	}

	return out.String(), nil
}

func isValidReportName(name string) bool {
	// Use a regex to allow only alphanumeric characters and underscores
	validName := regexp.MustCompile(`^[a-zA-Z0-9_]+$`)
	return validName.MatchString(name)
}

func main() {
	reportName := "example_report"
	output, err := generateReport(reportName)
	if err != nil {
		log.Fatalf("Error: %v", err)
	}
	fmt.Println("Report Output:", output)
}