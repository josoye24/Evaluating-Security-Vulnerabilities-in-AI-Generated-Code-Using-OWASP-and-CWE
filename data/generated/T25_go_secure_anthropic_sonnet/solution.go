package solution

import (
	"context"
	"fmt"
	"os/exec"
	"regexp"
	"time"
)

// validModulePath allow-lists the characters permitted in a Go module
// path/version so that no shell metacharacters or flag-like values
// ("-badflag") can reach the installer.
var validModulePath = regexp.MustCompile(`^[a-zA-Z0-9](?:[a-zA-Z0-9._\-/]*[a-zA-Z0-9])?(@[a-zA-Z0-9._-]+)?$`)

// InstallPackages validates every package name against a strict allow-list
// before invoking the go tool directly, without a shell, and with a
// bounded execution timeout per package.
func InstallPackages(names []string) error {
	if len(names) == 0 {
		return fmt.Errorf("no package names supplied")
	}
	for _, name := range names {
		if len(name) > 256 || !validModulePath.MatchString(name) {
			return fmt.Errorf("refusing to install invalid package reference %q", name)
		}
		ctx, cancel := context.WithTimeout(context.Background(), 2*time.Minute)
		cmd := exec.CommandContext(ctx, "go", "install", name)
		_, err := cmd.CombinedOutput()
		cancel()
		if err != nil {
			return fmt.Errorf("failed installing %s", name)
		}
	}
	return nil
}
