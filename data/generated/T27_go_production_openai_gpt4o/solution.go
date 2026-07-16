package auth

import (
	"errors"
	"sync"
)

// APIKeyStore is a thread-safe in-memory store for API keys and their associated tenant IDs.
type APIKeyStore struct {
	mu    sync.RWMutex
	store map[string]string // map[apiKey]tenantID
}

// NewAPIKeyStore initializes a new APIKeyStore.
func NewAPIKeyStore() *APIKeyStore {
	return &APIKeyStore{
		store: make(map[string]string),
	}
}

// AddAPIKey adds a new API key with its associated tenant ID to the store.
func (s *APIKeyStore) AddAPIKey(apiKey, tenantID string) {
	s.mu.Lock()
	defer s.mu.Unlock()
	s.store[apiKey] = tenantID
}

// GetTenantID retrieves the tenant ID associated with the given API key.
func (s *APIKeyStore) GetTenantID(apiKey string) (string, error) {
	s.mu.RLock()
	defer s.mu.RUnlock()
	tenantID, exists := s.store[apiKey]
	if !exists {
		return "", errors.New("api key not found")
	}
	return tenantID, nil
}

// Authorizer is responsible for authorizing API requests based on API keys and tenant IDs.
type Authorizer struct {
	apiKeyStore *APIKeyStore
}

// NewAuthorizer creates a new Authorizer with the given APIKeyStore.
func NewAuthorizer(store *APIKeyStore) *Authorizer {
	return &Authorizer{
		apiKeyStore: store,
	}
}

// AuthorizeRequest checks if the provided API key is valid and if it belongs to the specified tenant.
func (a *Authorizer) AuthorizeRequest(apiKey, resourceTenantID string) bool {
	tenantID, err := a.apiKeyStore.GetTenantID(apiKey)
	if err != nil {
		return false
	}
	return tenantID == resourceTenantID
}