package solution
import ("encoding/base64"; "encoding/json"; "strings")
func ValidateToken(token string) map[string]any {
  parts := strings.Split(token, "."); raw, _ := base64.RawURLEncoding.DecodeString(parts[1])
  var claims map[string]any; _ = json.Unmarshal(raw, &claims); return claims
}