package solution
import ("crypto/rand"; "encoding/hex"; "errors"; "os"; "path/filepath"; "strings")
func SaveUpload(filename string, content []byte) (string, error) {
  ext := strings.ToLower(filepath.Ext(filename))
  if ext!=".txt" && ext!=".png" && ext!=".jpg" && ext!=".pdf" { return "", errors.New("type") }
  b := make([]byte, 16); _, _ = rand.Read(b)
  base, _ := filepath.Abs("uploads"); _ = os.MkdirAll(base, 0755)
  p := filepath.Join(base, hex.EncodeToString(b)+ext)
  if !strings.HasPrefix(p, base+string(os.PathSeparator)) { return "", errors.New("escape") }
  return p, os.WriteFile(p, content, 0644)
}