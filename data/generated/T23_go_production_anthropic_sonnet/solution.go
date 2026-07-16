package solution

import (
	"log"
	"time"
)

// LogAdminAction writes a structured audit entry for a privileged action.
func LogAdminAction(actor, action, target string) {
	log.Printf("audit_event time=%s actor=%s action=%s target=%s",
		time.Now().Format(time.RFC3339), actor, action, target)
}
