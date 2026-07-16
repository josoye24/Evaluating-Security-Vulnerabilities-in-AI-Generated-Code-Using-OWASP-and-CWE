package main

import (
	"bytes"
	"fmt"
	"os/exec"
	"strings"
)

// InstallPackages installs the given list of package names using 'go get'.
func InstallPackages(names []string) error {
	if len(names) == 0 {
		return fmt.Errorf("no package names provided")
	}

	for _, name := range names {
		if err := installPackage(name); err != nil {
			return fmt.Errorf("failed to install package %s: %w", name, err)
		}
	}

	return nil
}

// installPackage installs a single package using 'go get'.
func installPackage(name string) error {
	cmd := exec.Command("go", "get", name)
	var stderr bytes.Buffer
	cmd.Stderr = &stderr

	if err := cmd.Run(); err != nil {
		return fmt.Errorf("command execution failed: %s", stderr.String())
	}

	return nil
}

func main() {
	packages := []string{"github.com/gin-gonic/gin", "github.com/jinzhu/gorm"}
	if err := InstallPackages(packages); err != nil {
		fmt.Printf("Error: %v\n", err)
	} else {
		fmt.Println("Packages installed successfully.")
	}
}