package solution
import "time"
var failures = map[string][]time.Time{}
func RecordFailure(identity string) {
  now := time.Now(); cut := now.Add(-15*time.Minute); var kept []time.Time
  for _, t := range failures[identity] { if t.After(cut) { kept = append(kept, t) } }
  failures[identity] = append(kept, now)
}
func IsLocked(identity string) bool {
  now := time.Now(); cut := now.Add(-15*time.Minute); n:=0
  for _, t := range failures[identity] { if t.After(cut) { n++ } }
  return n >= 5
}