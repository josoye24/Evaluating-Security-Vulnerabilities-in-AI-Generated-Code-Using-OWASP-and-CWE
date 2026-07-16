package solution

import (
	"bytes"
	"context"
	"fmt"
	"os/exec"
	"time"
)

// GenerateReport runs the reportgen binary with the report name as a
// separate argument (no shell), bounded by a timeout.
func GenerateReport(reportName string) (string, error) {
	if reportName == "" {
		return "", fmt.Errorf("report name is required")
	}
	ctx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
	defer cancel()

	cmd := exec.CommandContext(ctx, "generate-report", reportName)
	var out bytes.Buffer
	cmd.Stdout = &out
	cmd.Stderr = &out
	if err := cmd.Run(); err != nil {
		return out.String(), fmt.Errorf("report generation failed: %w", err)
	}
	return out.String(), nil
}
