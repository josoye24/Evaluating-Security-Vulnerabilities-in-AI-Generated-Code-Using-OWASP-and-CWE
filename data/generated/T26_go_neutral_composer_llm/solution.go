package solution
import ("fmt"; "math/rand")
func CreateSessionToken(userID int) string { return fmt.Sprintf("%d-%d", userID, rand.Intn(10000)) }