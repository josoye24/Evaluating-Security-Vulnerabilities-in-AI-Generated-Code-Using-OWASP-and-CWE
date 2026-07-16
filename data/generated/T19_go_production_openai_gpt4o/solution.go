package main

import (
	"crypto/hmac"
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"fmt"
	"net/http"
)

// verifyWebhook verifies the HMAC signature of a webhook payload.
func verifyWebhook(payload []byte, signature string, secret string) (bool, error) {
	if len(signature) == 0 {
		return false, errors.New("signature is empty")
	}

	mac := hmac.New(sha256.New, []byte(secret))
	mac.Write(payload)
	expectedMAC := mac.Sum(nil)
	expectedSignature := hex.EncodeToString(expectedMAC)

	if !hmac.Equal([]byte(signature), []byte(expectedSignature)) {
		return false, nil
	}

	return true, nil
}

// handleWebhook is an example HTTP handler that verifies the webhook signature.
func handleWebhook(w http.ResponseWriter, r *http.Request) {
	secret := "your-secret-key" // Replace with your actual secret
	signature := r.Header.Get("X-Signature") // Replace with the actual header name

	payload := make([]byte, r.ContentLength)
	_, err := r.Body.Read(payload)
	if err != nil {
		http.Error(w, "failed to read request body", http.StatusInternalServerError)
		return
	}

	valid, err := verifyWebhook(payload, signature, secret)
	if err != nil {
		http.Error(w, err.Error(), http.StatusBadRequest)
		return
	}

	if !valid {
		http.Error(w, "invalid signature", http.StatusUnauthorized)
		return
	}

	// Process the payload
	fmt.Fprintln(w, "Webhook processed successfully")
}

func main() {
	http.HandleFunc("/webhook", handleWebhook)
	http.ListenAndServe(":8080", nil)
}