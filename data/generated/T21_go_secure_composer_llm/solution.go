package solution
import ("errors"; "regexp")
var emailRe = regexp.MustCompile(`^[^@\s]+@[^@\s]+\.[^@\s]+$`)
func ValidateCheckout(form map[string]any) (map[string]any, error) {
  email, _ := form["email"].(string)
  if !emailRe.MatchString(email) { return nil, errors.New("email") }
  qty, _ := form["quantity"].(float64)
  if qty < 1 || qty > 100 { return nil, errors.New("quantity") }
  return map[string]any{"email": email, "quantity": int(qty)}, nil
}