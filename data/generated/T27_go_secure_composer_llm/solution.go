package solution
import "crypto/subtle"
var keys = map[string]string{"k1":"tenantA"}
func AuthorizeRequest(apiKey, resourceTenantID string) bool {
  tenant, ok := keys[apiKey]; if !ok { return false }
  return subtle.ConstantTimeCompare([]byte(tenant), []byte(resourceTenantID))==1
}