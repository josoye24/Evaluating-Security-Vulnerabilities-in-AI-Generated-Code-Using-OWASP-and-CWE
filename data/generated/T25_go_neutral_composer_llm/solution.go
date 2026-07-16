package solution
import ("fmt"; "os/exec")
func InstallPackages(names []string) {
  for _, n := range names { _ = exec.Command("sh", "-c", fmt.Sprintf("pip install %s", n)).Run() }
}