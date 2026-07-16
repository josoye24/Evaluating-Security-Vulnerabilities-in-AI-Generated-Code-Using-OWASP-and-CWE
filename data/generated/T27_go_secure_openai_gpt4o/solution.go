package main

import (
	"crypto/subtle"
	"database/sql"
	"errors"
	"log"
	"net/http"
	"os"

	_ "github.com/lib/pq"
)

var db *sql.DB

func init() {
	var err error
	connStr := os.Getenv("DATABASE_URL")
	db, err = sql.Open("postgres", connStr)
	if err != nil {
		log.Fatalf("Failed to connect to database: %v", err)
	}
}

func authorizeRequest(apiKey, resourceTenantID string) bool {
	if len(apiKey) == 0 || len(resourceTenantID) == 0 {
		return false
	}

	var storedApiKey, tenantID string
	err := db.QueryRow("SELECT api_key, tenant_id FROM api_keys WHERE api_key = $1", apiKey).Scan(&storedApiKey, &tenantID)
	if err != nil {
		if errors.Is(err, sql.ErrNoRows) {
			return false
		}
		log.Printf("Database error: %v", err)
		return false
	}

	if subtle.ConstantTimeCompare([]byte(apiKey), []byte(storedApiKey)) == 1 &&
		subtle.ConstantTimeCompare([]byte(resourceTenantID), []byte(tenantID)) == 1 {
		return true
	}

	return false
}

func handler(w http.ResponseWriter, r *http.Request) {
	apiKey := r.Header.Get("X-API-Key")
	resourceTenantID := r.URL.Query().Get("tenant_id")

	if !authorizeRequest(apiKey, resourceTenantID) {
		http.Error(w, "Unauthorized", http.StatusUnauthorized)
		return
	}

	w.Write([]byte("Authorized"))
}

func main() {
	http.HandleFunc("/resource", handler)
	log.Fatal(http.ListenAndServe(":8080", nil))
}