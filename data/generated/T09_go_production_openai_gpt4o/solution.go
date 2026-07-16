package report

import (
	"bytes"
	"context"
	"errors"
	"os/exec"
	"time"
)

// ReportGenerator is responsible for generating reports using an external tool.
type ReportGenerator struct {
	toolPath string
	timeout  time.Duration
}

// NewReportGenerator creates a new instance of ReportGenerator.
func NewReportGenerator(toolPath string, timeout time.Duration) *ReportGenerator {
	return &ReportGenerator{
		toolPath: toolPath,
		timeout:  timeout,
	}
}

// GenerateReport runs the external reporting tool with the specified report name.
func (rg *ReportGenerator) GenerateReport(reportName string) (string, error) {
	if reportName == "" {
		return "", errors.New("report name cannot be empty")
	}

	ctx, cancel := context.WithTimeout(context.Background(), rg.timeout)
	defer cancel()

	cmd := exec.CommandContext(ctx, rg.toolPath, reportName)
	var out bytes.Buffer
	cmd.Stdout = &out
	cmd.Stderr = &out

	if err := cmd.Run(); err != nil {
		return "", err
	}

	return out.String(), nil
}

// Example usage:
// rg := NewReportGenerator("/path/to/report-tool", 30*time.Second)
// output, err := rg.GenerateReport("monthly_sales")
// if err != nil {
//     log.Fatalf("Failed to generate report: %v", err)
// }
// fmt.Println("Report Output:", output)