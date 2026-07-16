package solution

import (
	"bytes"
	"encoding/json"
	"fmt"
)

// RestoreState decodes a client-provided JSON blob into a generic map.
func RestoreState(blob []byte) (map[string]interface{}, error) {
	if len(blob) == 0 {
		return nil, fmt.Errorf("state blob is empty")
	}
	var state map[string]interface{}
	dec := json.NewDecoder(bytes.NewReader(blob))
	if err := dec.Decode(&state); err != nil {
		return nil, fmt.Errorf("could not decode state: %w", err)
	}
	return state, nil
}
