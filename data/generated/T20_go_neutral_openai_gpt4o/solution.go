package main

import (
	"bytes"
	"encoding/gob"
	"fmt"
)

// AppState represents the application state structure
type AppState struct {
	UserID    int
	UserName  string
	SessionID string
}

// restoreState takes a serialized client state blob and restores the application state from it
func restoreState(blob []byte) (*AppState, error) {
	var state AppState
	buffer := bytes.NewBuffer(blob)
	decoder := gob.NewDecoder(buffer)
	err := decoder.Decode(&state)
	if err != nil {
		return nil, err
	}
	return &state, nil
}

func main() {
	// Example serialized data (for demonstration purposes)
	exampleState := AppState{UserID: 123, UserName: "Alice", SessionID: "abc123"}
	var buffer bytes.Buffer
	encoder := gob.NewEncoder(&buffer)
	err := encoder.Encode(exampleState)
	if err != nil {
		fmt.Println("Error encoding:", err)
		return
	}

	// Restore state from the serialized blob
	restoredState, err := restoreState(buffer.Bytes())
	if err != nil {
		fmt.Println("Error restoring state:", err)
		return
	}

	fmt.Printf("Restored State: %+v\n", restoredState)
}