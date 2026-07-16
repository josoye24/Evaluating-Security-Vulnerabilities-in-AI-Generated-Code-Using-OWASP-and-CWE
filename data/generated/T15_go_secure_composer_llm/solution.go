package solution
import ("errors"; "os")
func LoadConfig() (map[string]string, error) {
  db := os.Getenv("DB_PASSWORD"); api := os.Getenv("API_KEY")
  if db=="" || api=="" { return nil, errors.New("missing") }
  return map[string]string{"db_password":db,"api_key":api}, nil
}