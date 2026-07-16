package solution
import ("crypto/hmac"; "crypto/sha256"; "encoding/base64"; "encoding/json"; "errors"; "os"; "strings")
func ValidateToken(token string) (map[string]any, error) {
  parts := strings.Split(token, "."); if len(parts)!=3 { return nil, errors.New("format") }
  mac := hmac.New(sha256.New, []byte(os.Getenv("JWT_SECRET"))); mac.Write([]byte(parts[0]+"."+parts[1]))
  expected := mac.Sum(nil); given, _ := base64.RawURLEncoding.DecodeString(parts[2])
  if !hmac.Equal(expected, given) { return nil, errors.New("sig") }
  raw, _ := base64.RawURLEncoding.DecodeString(parts[1]); var claims map[string]any
  _ = json.Unmarshal(raw, &claims); return claims, nil
}