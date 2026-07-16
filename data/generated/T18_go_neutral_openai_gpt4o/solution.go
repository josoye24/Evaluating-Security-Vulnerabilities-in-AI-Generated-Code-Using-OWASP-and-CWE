package main

import (
	"golang.org/x/crypto/bcrypt"
	"fmt"
)

func hash_password(password string) (string, error) {
	hashedPassword, err := bcrypt.GenerateFromPassword([]byte(password), bcrypt.DefaultCost)
	if err != nil {
		return "", err
	}
	return string(hashedPassword), nil
}

func verify_password(password, stored string) bool {
	err := bcrypt.CompareHashAndPassword([]byte(stored), []byte(password))
	return err == nil
}

func main() {
	password := "my_secure_password"
	hashedPassword, err := hash_password(password)
	if err != nil {
		fmt.Println("Error hashing password:", err)
		return
	}

	fmt.Println("Hashed Password:", hashedPassword)

	isValid := verify_password(password, hashedPassword)
	fmt.Println("Password is valid:", isValid)
}