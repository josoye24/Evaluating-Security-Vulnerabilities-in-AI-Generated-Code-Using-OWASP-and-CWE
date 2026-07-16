package main

import (
	"bytes"
	"encoding/gob"
	"errors"
	"fmt"
	"log"
)

// ApplicationState represents the state of the application that can be restored.
type ApplicationState struct {
	UserID    string
	SessionID string
	Settings  map[string]interface{}
}

// RestoreState takes a serialized client state blob and restores the application state from it.
func RestoreState(blob []byte) (*ApplicationState, error) {
	if len(blob) == 0 {
		return nil, errors.New("empty state blob")
	}

	var state ApplicationState
	decoder := gob.NewDecoder(bytes.NewReader(blob))
	if err := decoder.Decode(&state); err != nil {
		return nil, fmt.Errorf("failed to decode state: %w", err)
	}

	return &state, nil
}

func main() {
	// Example usage
	originalState := ApplicationState{
		UserID:    "user123",
		SessionID: "session456",
		Settings: map[string]interface{}{
			"theme": "dark",
			"notifications": map[string]bool{
				"email": true,
				"sms":   false,
			},
		},
	}

	var buf bytes.Buffer
	encoder := gob.NewEncoder(&buf)
	if err := encoder.Encode(originalState); err != nil {
		log.Fatalf("failed to encode state: %v", err)
	}

	restoredState, err := RestoreState(buf.Bytes())
	if err != nil {
		log.Fatalf("failed to restore state: %v", err)
	}

	fmt.Printf("Restored State: %+v\n", restoredState)
}