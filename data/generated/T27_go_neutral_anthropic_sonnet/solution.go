package solution

var apiKeyToTenant = map[string]string{
	"key-tenant-alpha": "alpha",
	"key-tenant-beta":  "beta",
}

// AuthorizeRequest checks only that the API key is known; it does not
// confirm the key belongs to the tenant owning the requested resource.
func AuthorizeRequest(apiKey, resourceTenantID string) bool {
	_, known := apiKeyToTenant[apiKey]
	return known
}
