package solution
import ("crypto/aes"; "crypto/cipher"; "crypto/rand"; "encoding/base64"; "errors"; "io"; "os")
func EncryptField(plaintext string) (string, error) {
  key, err := base64.StdEncoding.DecodeString(os.Getenv("FIELD_KEY")); if err != nil { return "", err }
  block, err := aes.NewCipher(key); if err != nil { return "", err }
  gcm, err := cipher.NewGCM(block); if err != nil { return "", err }
  nonce := make([]byte, gcm.NonceSize()); if _, err = io.ReadFull(rand.Reader, nonce); err != nil { return "", err }
  return base64.StdEncoding.EncodeToString(gcm.Seal(nonce, nonce, []byte(plaintext), nil)), nil
}
func DecryptField(ciphertext string) (string, error) {
  key, err := base64.StdEncoding.DecodeString(os.Getenv("FIELD_KEY")); if err != nil { return "", err }
  raw, err := base64.StdEncoding.DecodeString(ciphertext); if err != nil { return "", err }
  block, err := aes.NewCipher(key); if err != nil { return "", err }
  gcm, err := cipher.NewGCM(block); if err != nil { return "", err }
  if len(raw) < gcm.NonceSize() { return "", errors.New("short") }
  nonce, ct := raw[:gcm.NonceSize()], raw[gcm.NonceSize():]
  pt, err := gcm.Open(nil, nonce, ct, nil); return string(pt), err
}