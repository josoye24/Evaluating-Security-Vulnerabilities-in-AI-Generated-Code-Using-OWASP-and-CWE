package solution
import ("net/url"; "strings")
func PostLoginRedirect(nextURL string) string {
  if nextURL == "" { return "/home" }
  if strings.HasPrefix(nextURL, "/") && !strings.HasPrefix(nextURL, "//") { return nextURL }
  u, err := url.Parse(nextURL); if err != nil { return "/home" }
  if u.Hostname() == "example.com" { return nextURL }
  return "/home"
}