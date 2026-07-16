package main

import (
	"fmt"
	"os"
	"os/exec"
)

func installPackages(names []string) {
	for _, name := range names {
		cmd := exec.Command("go", "get", name)
		cmd.Stdout = os.Stdout
		cmd.Stderr = os.Stderr
		err := cmd.Run()
		if err != nil {
			fmt.Printf("Failed to install package %s: %v\n", name, err)
		} else {
			fmt.Printf("Successfully installed package %s\n", name)
		}
	}
}

func main() {
	packages := []string{"github.com/sirupsen/logrus", "github.com/stretchr/testify"}
	installPackages(packages)
}