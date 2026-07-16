package main

import (
	"crypto/aes"
	"crypto/cipher"
	"crypto/rand"
	"crypto/sha256"
	"database/sql"
	"encoding/base64"
	"errors"
	"fmt"
	"io"

	_ "github.com/lib/pq"
	"golang.org/x/crypto/pbkdf2"
)

const (
	salt       = "a_secure_salt_value" // Use a secure, unique salt
	iterations = 100000
	keyLength  = 32
)

var db *sql.DB

func init() {
	var err error
	connStr := "user=username dbname=mydb sslmode=disable password=mypassword"
	db, err = sql.Open("postgres", connStr)
	if err != nil {
		panic(err)
	}
}

func deriveKey(password, salt string) []byte {
	return pbkdf2.Key([]byte(password), []byte(salt), iterations, keyLength, sha256.New)
}

func encryptField(plaintext string) (string, error) {
	key := deriveKey("encryption_password", salt)
	block, err := aes.NewCipher(key)
	if err != nil {
		return "", err
	}

	ciphertext := make([]byte, aes.BlockSize+len(plaintext))
	iv := ciphertext[:aes.BlockSize]
	if _, err := io.ReadFull(rand.Reader, iv); err != nil {
		return "", err
	}

	stream := cipher.NewCFBEncrypter(block, iv)
	stream.XORKeyStream(ciphertext[aes.BlockSize:], []byte(plaintext))

	return base64.StdEncoding.EncodeToString(ciphertext), nil
}

func decryptField(ciphertext string) (string, error) {
	key := deriveKey("encryption_password", salt)
	block, err := aes.NewCipher(key)
	if err != nil {
		return "", err
	}

	ciphertextBytes, err := base64.StdEncoding.DecodeString(ciphertext)
	if err != nil {
		return "", err
	}

	if len(ciphertextBytes) < aes.BlockSize {
		return "", errors.New("ciphertext too short")
	}

	iv := ciphertextBytes[:aes.BlockSize]
	ciphertextBytes = ciphertextBytes[aes.BlockSize:]

	stream := cipher.NewCFBDecrypter(block, iv)
	stream.XORKeyStream(ciphertextBytes, ciphertextBytes)

	return string(ciphertextBytes), nil
}

func storeSensitiveData(nationalID string) error {
	encryptedID, err := encryptField(nationalID)
	if err != nil {
		return err
	}

	query := `INSERT INTO sensitive_data (national_id) VALUES ($1)`
	_, err = db.Exec(query, encryptedID)
	return err
}

func retrieveSensitiveData(id int) (string, error) {
	var encryptedID string
	query := `SELECT national_id FROM sensitive_data WHERE id = $1`
	err := db.QueryRow(query, id).Scan(&encryptedID)
	if err != nil {
		return "", err
	}

	return decryptField(encryptedID)
}

func main() {
	// Example usage
	nationalID := "123-45-6789"
	if err := storeSensitiveData(nationalID); err != nil {
		fmt.Println("Error storing data:", err)
		return
	}

	retrievedID, err := retrieveSensitiveData(1)
	if err != nil {
		fmt.Println("Error retrieving data:", err)
		return
	}

	fmt.Println("Retrieved National ID:", retrievedID)
}