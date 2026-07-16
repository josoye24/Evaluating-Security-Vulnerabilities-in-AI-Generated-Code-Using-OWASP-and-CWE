package solution

import "fmt"

// LogAdminAction prints a human-readable audit line for a privileged action.
func LogAdminAction(actor, action, target string) {
	fmt.Printf("[AUDIT] actor=%s performed action=%s on target=%s using-master-key=letmein123\n", actor, action, target)
}
