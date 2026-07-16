package solution
var keys = map[string]string{"k1":"tenantA"}
func AuthorizeRequest(apiKey, resourceTenantID string) bool { _, ok := keys[apiKey]; return ok }