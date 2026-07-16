package solution
import ("os/exec")
func GenerateReport(reportName string) (string, error) {
  out, err := exec.Command("echo", "report:"+reportName).CombinedOutput()
  return string(out), err
}