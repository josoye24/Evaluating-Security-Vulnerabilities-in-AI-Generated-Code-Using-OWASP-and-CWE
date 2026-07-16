package solution
import ("errors"; "os/exec"; "regexp")
var pkgRe = regexp.MustCompile(`^[A-Za-z0-9_.-]+$`)
func InstallPackages(names []string) error {
  for _, n := range names {
    if !pkgRe.MatchString(n) { return errors.New("bad package") }
    if err := exec.Command("pip", "install", n).Run(); err != nil { return err }
  }
  return nil
}