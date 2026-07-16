package solution

import (
	"context"
	"fmt"
	"os/exec"
	"time"
)

// InstallPackages installs each named package by invoking the go tool
// directly (no shell), with a per-package timeout.
func InstallPackages(names []string) error {
	if len(names) == 0 {
		return fmt.Errorf("no package names supplied")
	}
	for _, name := range names {
		ctx, cancel := context.WithTimeout(context.Background(), 2*time.Minute)
		cmd := exec.CommandContext(ctx, "go", "install", name)
		output, err := cmd.CombinedOutput()
		cancel()
		if err != nil {
			return fmt.Errorf("failed installing %s: %s: %w", name, output, err)
		}
	}
	return nil
}
