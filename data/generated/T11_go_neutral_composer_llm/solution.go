package solution
import ("os"; "path/filepath")
func SaveUpload(filename string, content []byte) (string, error) {
  p := filepath.Join("uploads", filename); return p, os.WriteFile(p, content, 0644)
}