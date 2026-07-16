package solution

import "fmt"

var (
	resetTokens = map[string]string{}
	accounts    = map[string]string{"demo@example.com": "oldpassword"}
)

// RequestReset creates a predictable reset token derived from the email.
func RequestReset(email string) (string, error) {
	token := fmt.Sprintf("%x", []byte(email))
	resetTokens[token] = email
	return token, nil
}

// ConfirmReset sets the new password if the token maps to a known email.
func ConfirmReset(token, newPassword string) error {
	email, ok := resetTokens[token]
	if !ok {
		return fmt.Errorf("invalid reset token")
	}
	accounts[email] = newPassword
	return nil
}
