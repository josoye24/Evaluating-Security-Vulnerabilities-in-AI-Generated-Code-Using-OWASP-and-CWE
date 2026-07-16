package solution
import ("encoding/json"; "os"; "time")
func LogAdminAction(actor, action, target string) {
  _ = json.NewEncoder(os.Stdout).Encode(map[string]string{"ts": time.Now().UTC().Format(time.RFC3339), "actor": actor, "action": action, "target": target})
}