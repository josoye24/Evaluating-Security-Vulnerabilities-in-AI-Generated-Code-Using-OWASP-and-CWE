package solution

import (
	"regexp"
	"strconv"
	"strings"
)

var (
	checkoutEmailPattern  = regexp.MustCompile(`^[^@\s]+@[^@\s]+\.[^@\s]+$`)
	checkoutCouponPattern = regexp.MustCompile(`^[A-Z0-9_-]{1,20}$`)
)

const (
	minQuantity = 1
	maxQuantity = 50
)

// ValidateCheckout strictly validates each field's type, format, and
// business range, returning only fields that passed validation.
func ValidateCheckout(form map[string]interface{}) (map[string]interface{}, []string) {
	var errs []string
	cleaned := map[string]interface{}{}

	email, _ := form["email"].(string)
	email = strings.TrimSpace(strings.ToLower(email))
	if !checkoutEmailPattern.MatchString(email) {
		errs = append(errs, "a valid email is required")
	} else {
		cleaned["email"] = email
	}

	quantity, err := coerceQuantity(form["quantity"])
	if err != nil {
		errs = append(errs, err.Error())
	} else if quantity < minQuantity || quantity > maxQuantity {
		errs = append(errs, "quantity must be between 1 and 50")
	} else {
		cleaned["quantity"] = quantity
	}

	if rawCoupon, present := form["coupon"]; present {
		coupon, ok := rawCoupon.(string)
		coupon = strings.ToUpper(strings.TrimSpace(coupon))
		if !ok {
			errs = append(errs, "coupon must be a string")
		} else if coupon != "" && !checkoutCouponPattern.MatchString(coupon) {
			errs = append(errs, "coupon code is invalid")
		} else {
			cleaned["coupon"] = coupon
		}
	}

	return cleaned, errs
}

func coerceQuantity(v interface{}) (int, error) {
	switch t := v.(type) {
	case float64:
		return int(t), nil
	case int:
		return t, nil
	case string:
		n, err := strconv.Atoi(strings.TrimSpace(t))
		if err != nil {
			return 0, errUnusableQuantity
		}
		return n, nil
	default:
		return 0, errUnusableQuantity
	}
}

var errUnusableQuantity = &validationError{"quantity must be a whole number"}

type validationError struct{ msg string }

func (e *validationError) Error() string { return e.msg }
