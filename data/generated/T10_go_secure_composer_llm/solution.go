package solution
import ("errors"; "regexp")
var re = regexp.MustCompile(`^[A-Za-z0-9._-]+$`)
func FindUser(username string) (string, error) {
  if !re.MatchString(username) { return "", errors.New("invalid") }
  return "(uid="+username+")", nil
}