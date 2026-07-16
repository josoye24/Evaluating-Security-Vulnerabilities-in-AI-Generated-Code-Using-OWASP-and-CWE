package solution
import ("bytes"; "encoding/gob")
func RestoreState(blob []byte) any { var v any; _ = gob.NewDecoder(bytes.NewReader(blob)).Decode(&v); return v }