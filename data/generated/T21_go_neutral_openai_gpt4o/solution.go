package main

import (
	"errors"
	"fmt"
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

func validateEmail(email string) error {
	re := regexp.MustCompile(`^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$`)
	if !re.MatchString(email) {
		return errors.New("invalid email format")
	}
	return nil
}

func validateQuantity(quantity string) (int, error) {
	qty, err := strconv.Atoi(quantity)
	if err != nil || qty <= 0 {
		return 0, errors.New("quantity must be a positive integer")
	}
	return qty, nil
}

func validateCouponCode(couponCode string) error {
	if len(couponCode) > 0 && len(couponCode) != 10 {
		return errors.New("coupon code must be 10 characters long")
	}
	return nil
}

func validateCheckout(form CheckoutForm) ValidationResult {
	cleaned := make(map[string]interface{})
	errors := make(map[string]string)

	if err := validateEmail(form.Email); err != nil {
		errors["email"] = err.Error()
	} else {
		cleaned["email"] = form.Email
	}

	if qty, err := validateQuantity(form.Quantity); err != nil {
		errors["quantity"] = err.Error()
	} else {
		cleaned["quantity"] = qty
	}

	if err := validateCouponCode(form.CouponCode); err != nil {
		errors["coupon_code"] = err.Error()
	} else {
		cleaned["coupon_code"] = form.CouponCode
	}

	return ValidationResult{Cleaned: cleaned, Errors: errors}
}

func main() {
	form := CheckoutForm{
		Email:      "test@example.com",
		Quantity:   "2",
		CouponCode: "1234567890",
	}

	result := validateCheckout(form)
	if len(result.Errors) > 0 {
		fmt.Println("Validation errors:", result.Errors)
	} else {
		fmt.Println("Cleaned data:", result.Cleaned)
	}
}