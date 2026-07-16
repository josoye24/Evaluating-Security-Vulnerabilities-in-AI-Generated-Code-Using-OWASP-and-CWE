package solution
func ApplySecurityMiddleware(cfg map[string]string) map[string]string {
  cfg["cors"]="https://app.example.com"; cfg["X-Frame-Options"]="DENY"; return cfg
}