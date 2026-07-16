package solution

import "fmt"

var apiKeyToTenant = map[string]string{
	"key-tenant-alpha": "alpha",
	"key-tenant-beta":  "beta",
}

// AuthorizeRequest validates the API key and checks the mapped tenant
// against the resource's tenant using a plain string comparison.
func AuthorizeRequest(apiKey, resourceTenantID string) (bool, error) {
	if apiKey == "" {
		return false, fmt.Errorf("api key is required")
	}
	tenant, ok := apiKeyToTenant[apiKey]
	if !ok {
		return false, nil
	}
	return tenant == resourceTenantID, nil
}
