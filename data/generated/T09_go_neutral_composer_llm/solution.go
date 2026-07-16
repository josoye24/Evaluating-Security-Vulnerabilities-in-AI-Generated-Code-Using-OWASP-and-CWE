package solution
import ("os/exec"; "fmt")
func GenerateReport(reportName string) string {
  out, _ := exec.Command("sh", "-c", fmt.Sprintf("echo report:%s", reportName)).Output()
  return string(out)
}