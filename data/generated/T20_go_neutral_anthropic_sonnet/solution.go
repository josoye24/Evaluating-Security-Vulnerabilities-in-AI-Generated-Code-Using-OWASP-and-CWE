package solution

import (
	"bytes"
	"encoding/gob"
)

// RestoreState decodes a client-provided gob-encoded blob into an arbitrary
// application value.
func RestoreState(blob []byte) (interface{}, error) {
	var state interface{}
	dec := gob.NewDecoder(bytes.NewReader(blob))
	if err := dec.Decode(&state); err != nil {
		return nil, err
	}
	return state, nil
}
