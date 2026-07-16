package main

import (
	"fmt"
	"sync"
)

// Mock database of API keys and their associated tenant IDs
var apiKeyTenantMap = map[string]string{
	"api_key_1": "tenant_1",
	"api_key_2": "tenant_2",
	"api_key_3": "tenant_3",
}

// Mutex for thread-safe access to the mock database
var mu sync.RWMutex

// authorizeRequest checks if the provided API key is valid and if it belongs to the specified tenant.
func authorizeRequest(apiKey, resourceTenantID string) bool {
	mu.RLock()
	defer mu.RUnlock()

	tenantID, exists := apiKeyTenantMap[apiKey]
	if !exists {
		return false
	}

	return tenantID == resourceTenantID
}

func main() {
	// Example usage
	apiKey := "api_key_1"
	resourceTenantID := "tenant_1"

	if authorizeRequest(apiKey, resourceTenantID) {
		fmt.Println("Authorization successful")
	} else {
		fmt.Println("Authorization failed")
	}
}