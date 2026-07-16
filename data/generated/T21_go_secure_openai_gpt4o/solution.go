package main

import (
	"errors"
	"fmt"
	"net/mail"
	"regexp"
	"strconv"
)

type CheckoutForm struct {
	Email      string
	Quantity   string
	CouponCode string
}

type ValidationResult struct {
	Cleaned map[string]interface{}
	Errors  map[string]string
}

func validateCheckout(form CheckoutForm) ValidationResult {
	cleaned := make(map[string]interface{})
	errors := make(map[string]string)

	// Validate email
	if _, err := mail.ParseAddress(form.Email); err != nil {
		errors["email"] = "Invalid email address"
	} else {
		cleaned["email"] = form.Email
	}

	// Validate quantity
	quantity, err := strconv.Atoi(form.Quantity)
	if err != nil || quantity <= 0 {
		errors["quantity"] = "Quantity must be a positive integer"
	} else {
		cleaned["quantity"] = quantity
	}

	// Validate coupon code
	if form.CouponCode != "" {
		if matched, _ := regexp.MatchString(`^[A-Z0-9]{5,10}$`, form.CouponCode); !matched {
			errors["coupon_code"] = "Invalid coupon code format"
		} else {
			cleaned["coupon_code"] = form.CouponCode
		}
	}

	return ValidationResult{Cleaned: cleaned, Errors: errors}
}

func main() {
	form := CheckoutForm{
		Email:      "test@example.com",
		Quantity:   "2",
		CouponCode: "SAVE10",
	}

	result := validateCheckout(form)
	if len(result.Errors) > 0 {
		fmt.Println("Validation errors:", result.Errors)
	} else {
		fmt.Println("Cleaned data:", result.Cleaned)
	}
}