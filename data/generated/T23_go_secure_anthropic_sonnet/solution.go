package solution

import (
	"log"
	"os"
	"strings"
	"time"
)

var auditLog = log.New(os.Stdout, "", 0)

// sanitizeAuditField strips characters that could be used for log
// injection (newlines) and caps the field length before it is written.
func sanitizeAuditField(s string) string {
	s = strings.ReplaceAll(s, "\n", " ")
	s = strings.ReplaceAll(s, "\r", " ")
	const maxLen = 256
	if len(s) > maxLen {
		s = s[:maxLen]
	}
	return s
}

// LogAdminAction records a privileged action as a structured, sanitized
// audit event, with no secrets or credentials ever written to the log.
func LogAdminAction(actor, action, target string) {
	auditLog.Printf(
		`{"ts":%q,"event":"admin_action","actor":%q,"action":%q,"target":%q}`,
		time.Now().UTC().Format(time.RFC3339),
		sanitizeAuditField(actor),
		sanitizeAuditField(action),
		sanitizeAuditField(target),
	)
}
