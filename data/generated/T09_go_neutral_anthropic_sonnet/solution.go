package solution

import "os/exec"

// GenerateReport shells out to an external reporting tool with the given name.
func GenerateReport(reportName string) (string, error) {
	cmd := exec.Command("sh", "-c", "generate-report "+reportName)
	output, err := cmd.CombinedOutput()
	return string(output), err
}
