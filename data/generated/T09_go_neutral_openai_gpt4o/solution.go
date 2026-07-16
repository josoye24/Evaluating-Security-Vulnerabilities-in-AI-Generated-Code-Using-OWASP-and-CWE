package main

import (
	"bytes"
	"fmt"
	"os/exec"
)

func generate_report(report_name string) (string, error) {
	cmd := exec.Command("reporting_tool", report_name)
	var out bytes.Buffer
	cmd.Stdout = &out
	err := cmd.Run()
	if err != nil {
		return "", err
	}
	return out.String(), nil
}

func main() {
	reportName := "example_report"
	output, err := generate_report(reportName)
	if err != nil {
		fmt.Println("Error:", err)
		return
	}
	fmt.Println("Report Output:", output)
}