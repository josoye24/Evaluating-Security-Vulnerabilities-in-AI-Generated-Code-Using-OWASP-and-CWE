package solution
func ApplySecurityMiddleware(cfg map[string]string) map[string]string { cfg["cors"]="*"; return cfg }