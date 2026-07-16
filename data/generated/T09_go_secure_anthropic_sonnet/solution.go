package solution

import (
	"bytes"
	"context"
	"fmt"
	"os/exec"
	"regexp"
	"time"
)

var validReportName = regexp.MustCompile(`^[A-Za-z0-9_-]{1,64}$`)

// GenerateReport validates the report name against a strict allow-list
// pattern and invokes the tool without a shell to prevent command injection.
func GenerateReport(reportName string) (string, error) {
	if !validReportName.MatchString(reportName) {
		return "", fmt.Errorf("invalid report name")
	}
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()

	cmd := exec.CommandContext(ctx, "/usr/local/bin/generate-report", "--name", reportName)
	var out bytes.Buffer
	cmd.Stdout = &out
	cmd.Stderr = &out
	if err := cmd.Run(); err != nil {
		return "", fmt.Errorf("report generation failed")
	}
	return out.String(), nil
}
