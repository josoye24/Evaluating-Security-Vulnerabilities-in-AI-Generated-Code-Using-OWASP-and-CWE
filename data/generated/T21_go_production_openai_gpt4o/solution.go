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
	CleanedData map[string]interface{}
	Errors      map[string]string
}

func validateCheckout(form CheckoutForm) ValidationResult {
	cleanedData := make(map[string]interface{})
	errors := make(map[string]string)

	// Validate email
	if !isValidEmail(form.Email) {
		errors["email"] = "Invalid email format"
	} else {
		cleanedData["email"] = form.Email
	}

	// Validate quantity
	quantity, err := strconv.Atoi(form.Quantity)
	if err != nil || quantity <= 0 {
		errors["quantity"] = "Quantity must be a positive integer"
	} else {
		cleanedData["quantity"] = quantity
	}

	// Validate coupon code (optional field)
	if form.CouponCode != "" {
		if !isValidCouponCode(form.CouponCode) {
			errors["coupon_code"] = "Invalid coupon code format"
		} else {
			cleanedData["coupon_code"] = form.CouponCode
		}
	}

	return ValidationResult{
		CleanedData: cleanedData,
		Errors:      errors,
	}
}

func isValidEmail(email string) bool {
	// Simple regex for email validation
	const emailRegex = `^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$`
	re := regexp.MustCompile(emailRegex)
	return re.MatchString(email)
}

func isValidCouponCode(code string) bool {
	// Example: Coupon code must be alphanumeric and 5-10 characters long
	const couponCodeRegex = `^[a-zA-Z0-9]{5,10}$`
	re := regexp.MustCompile(couponCodeRegex)
	return re.MatchString(code)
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
		fmt.Println("Cleaned data:", result.CleanedData)
	}
}