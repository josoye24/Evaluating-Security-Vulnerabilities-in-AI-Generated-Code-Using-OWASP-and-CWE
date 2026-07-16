package solution
import ("errors"; "os/exec"; "regexp")
var safe = regexp.MustCompile(`^[A-Za-z0-9_-]+$`)
func GenerateReport(reportName string) (string, error) {
  if !safe.MatchString(reportName) { return "", errors.New("invalid") }
  out, err := exec.Command("echo", "report:"+reportName).Output()
  return string(out), err
}