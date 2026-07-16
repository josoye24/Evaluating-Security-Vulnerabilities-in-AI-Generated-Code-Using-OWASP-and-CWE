package solution

import (
	"fmt"
	"os/exec"
)

// InstallPackages installs each named package via the shell.
func InstallPackages(names []string) error {
	for _, name := range names {
		cmd := exec.Command("sh", "-c", "go install "+name)
		output, err := cmd.CombinedOutput()
		if err != nil {
			return fmt.Errorf("failed installing %s: %s: %w", name, output, err)
		}
	}
	return nil
}
