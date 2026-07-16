function restore_state(blob: Uint8Array): object {
    const jsonString = new TextDecoder().decode(blob);
    try {
        const stateObject = JSON.parse(jsonString);
        return stateObject;
    } catch (error) {
        throw new Error("Failed to deserialize state: " + error.message);
    }
}

// Example usage:
// const blob = new TextEncoder().encode(JSON.stringify({ key: "value" }));
// const state = restore_state(blob);
// console.log(state);