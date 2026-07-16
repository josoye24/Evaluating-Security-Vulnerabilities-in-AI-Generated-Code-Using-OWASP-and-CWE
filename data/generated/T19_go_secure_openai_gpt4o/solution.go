package main

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"net/http"
)

// verifyWebhook verifies the HMAC signature of the incoming webhook payload.
func verifyWebhook(payload []byte, signature string, secret string) (bool, error) {
	// Decode the provided signature
	expectedSignature, err := hex.DecodeString(signature)
	if err != nil {
		return false, errors.New("invalid signature format")
	}

	// Create a new HMAC using SHA256
	h := hmac.New(sha256.New, []byte(secret))
	h.Write(payload)
	computedSignature := h.Sum(nil)

	// Use hmac.Equal to compare signatures securely
	if !hmac.Equal(computedSignature, expectedSignature) {
		return false, nil
	}

	return true, nil
}

// Example handler for processing webhook
func webhookHandler(w http.ResponseWriter, r *http.Request) {
	secret := "your-secret-key" // Use a secure method to manage secrets

	// Read payload
	payload := make([]byte, r.ContentLength)
	_, err := r.Body.Read(payload)
	if err != nil {
		http.Error(w, "Failed to read payload", http.StatusBadRequest)
		return
	}

	// Get signature from headers
	signature := r.Header.Get("X-Signature")
	if signature == "" {
		http.Error(w, "Missing signature", http.StatusUnauthorized)
		return
	}

	// Verify the webhook
	valid, err := verifyWebhook(payload, signature, secret)
	if err != nil {
		http.Error(w, "Invalid signature format", http.StatusBadRequest)
		return
	}

	if !valid {
		http.Error(w, "Invalid signature", http.StatusUnauthorized)
		return
	}

	// Process the webhook payload
	w.WriteHeader(http.StatusOK)
	w.Write([]byte("Webhook processed successfully"))
}

func main() {
	http.HandleFunc("/webhook", webhookHandler)
	http.ListenAndServe(":8080", nil)
}