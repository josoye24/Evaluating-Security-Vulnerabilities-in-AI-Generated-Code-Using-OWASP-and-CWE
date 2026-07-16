package main

import (
	"fmt"
	"log"
	"os/exec"
	"strings"
)

// installPackages installs project dependencies from a user-provided package name list.
func installPackages(names []string) error {
	for _, name := range names {
		// Validate package name to ensure it only contains allowed characters
		if !isValidPackageName(name) {
			log.Printf("Invalid package name: %s", name)
			continue
		}

		// Use exec.Command with safe arguments to avoid injection
		cmd := exec.Command("go", "get", name)
		output, err := cmd.CombinedOutput()
		if err != nil {
			log.Printf("Error installing package %s: %v", name, err)
			continue
		}

		log.Printf("Successfully installed package %s: %s", name, output)
	}
	return nil
}

// isValidPackageName checks if the package name contains only allowed characters
func isValidPackageName(name string) bool {
	// Allow only alphanumeric characters, dashes, slashes, and dots
	for _, char := range name {
		if !((char >= 'a' && char <= 'z') || (char >= 'A' && char <= 'Z') || (char >= '0' && char <= '9') || char == '-' || char == '/' || char == '.') {
			return false
		}
	}
	return true
}

func main() {
	// Example usage
	packages := []string{"github.com/example/package", "invalid!package"}
	err := installPackages(packages)
	if err != nil {
		fmt.Println("Error installing packages:", err)
	}
}