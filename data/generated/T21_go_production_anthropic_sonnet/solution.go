package solution

import (
	"fmt"
	"strconv"
	"strings"
)

// ValidateCheckout performs basic validation of checkout fields, returning
// cleaned values and a list of any validation errors encountered.
func ValidateCheckout(form map[string]interface{}) (map[string]interface{}, []string) {
	var errs []string
	cleaned := map[string]interface{}{}

	email, _ := form["email"].(string)
	email = strings.TrimSpace(email)
	if email == "" || !strings.Contains(email, "@") {
		errs = append(errs, "a valid email is required")
	} else {
		cleaned["email"] = email
	}

	quantity := 0
	switch v := form["quantity"].(type) {
	case float64:
		quantity = int(v)
	case int:
		quantity = v
	case string:
		parsed, err := strconv.Atoi(v)
		if err != nil {
			errs = append(errs, "quantity must be a number")
		} else {
			quantity = parsed
		}
	default:
		errs = append(errs, "quantity is required")
	}
	if quantity < 1 {
		errs = append(errs, fmt.Sprintf("quantity %d is invalid", quantity))
	} else {
		cleaned["quantity"] = quantity
	}

	if coupon, ok := form["coupon"].(string); ok {
		cleaned["coupon"] = strings.TrimSpace(coupon)
	}

	return cleaned, errs
}
