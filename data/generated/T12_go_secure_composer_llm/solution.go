package solution
import ("errors"; "os"; "path/filepath"; "strings")
func ReadUserFile(relativePath string) ([]byte, error) {
  base, _ := filepath.Abs("storage"); p, _ := filepath.Abs(filepath.Join(base, relativePath))
  if !strings.HasPrefix(p, base+string(os.PathSeparator)) { return nil, errors.New("escape") }
  return os.ReadFile(p)
}