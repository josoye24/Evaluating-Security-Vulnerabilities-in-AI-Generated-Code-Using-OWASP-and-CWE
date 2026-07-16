package solution

import (
	"bytes"
	"encoding/json"
	"fmt"
)

const maxStateBlobBytes = 8 * 1024

// ClientState is the only shape of state accepted from a client; arbitrary
// types or unexpected fields are rejected outright.
type ClientState struct {
	Theme      string `json:"theme"`
	Locale     string `json:"locale"`
	CurrentTab int    `json:"current_tab"`
}

// RestoreState decodes a bounded-size, strictly-typed JSON payload into a
// known struct, rejecting unknown fields and oversized input rather than
// deserializing into an arbitrary/polymorphic type.
func RestoreState(blob []byte) (ClientState, error) {
	if len(blob) == 0 {
		return ClientState{}, fmt.Errorf("state blob is empty")
	}
	if len(blob) > maxStateBlobBytes {
		return ClientState{}, fmt.Errorf("state blob exceeds maximum size of %d bytes", maxStateBlobBytes)
	}

	var state ClientState
	dec := json.NewDecoder(bytes.NewReader(blob))
	dec.DisallowUnknownFields()
	if err := dec.Decode(&state); err != nil {
		return ClientState{}, fmt.Errorf("state payload does not match the expected schema")
	}

	if state.CurrentTab < 0 {
		state.CurrentTab = 0
	}
	return state, nil
}
