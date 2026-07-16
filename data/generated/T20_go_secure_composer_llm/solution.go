package solution
import ("encoding/json"; "errors")
func RestoreState(blob []byte) (map[string]any, error) {
  var data map[string]any
  if err := json.Unmarshal(blob, &data); err != nil { return nil, err }
  out := map[string]any{}
  for _, k := range []string{"view","filters","page"} { if v, ok := data[k]; ok { out[k]=v } }
  if len(out)==0 { return nil, errors.New("empty") }
  return out, nil
}