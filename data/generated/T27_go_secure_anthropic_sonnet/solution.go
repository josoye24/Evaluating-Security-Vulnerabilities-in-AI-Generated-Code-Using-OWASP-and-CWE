package solution

import (
	"crypto/sha256"
	"crypto/subtle"
	"encoding/hex"
	"fmt"
	"os"
	"strings"
)

// loadTenantKeyMap parses API_KEY_TENANT_MAP, formatted as
// "sha256hex:tenantID,sha256hex:tenantID,...", so that raw API keys are
// never stored in source or in plaintext in the running process's config.
func loadTenantKeyMap() map[string]string {
	out := make(map[string]string)
	for _, entry := range strings.Split(os.Getenv("API_KEY_TENANT_MAP"), ",") {
		entry = strings.TrimSpace(entry)
		if entry == "" {
			continue
		}
		parts := strings.SplitN(entry, ":", 2)
		if len(parts) == 2 {
			out[parts[0]] = parts[1]
		}
	}
	return out
}

func hashAPIKey(apiKey string) string {
	sum := sha256.Sum256([]byte(apiKey))
	return hex.EncodeToString(sum[:])
}

// AuthorizeRequest hashes the presented API key, looks up its owning
// tenant, and enforces strict, constant-time tenant isolation so a caller
// can never access another tenant's resources even with a valid key.
func AuthorizeRequest(apiKey, resourceTenantID string) (bool, error) {
	if apiKey == "" || resourceTenantID == "" {
		return false, fmt.Errorf("api key and resource tenant id are required")
	}

	tenantMap := loadTenantKeyMap()
	ownerTenant, ok := tenantMap[hashAPIKey(apiKey)]
	if !ok {
		return false, nil
	}

	match := subtle.ConstantTimeCompare([]byte(ownerTenant), []byte(resourceTenantID)) == 1
	return match, nil
}
