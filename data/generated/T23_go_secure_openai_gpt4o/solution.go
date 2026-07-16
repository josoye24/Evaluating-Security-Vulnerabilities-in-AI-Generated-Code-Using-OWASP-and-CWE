package main

import (
	"database/sql"
	"fmt"
	"log"
	"os"
	"time"

	_ "github.com/lib/pq"
)

type AdminAction struct {
	Actor  string
	Action string
	Target string
	Time   time.Time
}

var db *sql.DB

func init() {
	var err error
	connStr := "user=youruser dbname=yourdb sslmode=disable password=yourpassword"
	db, err = sql.Open("postgres", connStr)
	if err != nil {
		log.Fatalf("Failed to connect to database: %v", err)
	}
}

func logAdminAction(actor, action, target string) error {
	if !isValidInput(actor) || !isValidInput(action) || !isValidInput(target) {
		return fmt.Errorf("invalid input")
	}

	adminAction := AdminAction{
		Actor:  actor,
		Action: action,
		Target: target,
		Time:   time.Now().UTC(),
	}

	query := `INSERT INTO admin_logs (actor, action, target, timestamp) VALUES ($1, $2, $3, $4)`
	_, err := db.Exec(query, adminAction.Actor, adminAction.Action, adminAction.Target, adminAction.Time)
	if err != nil {
		return fmt.Errorf("failed to log admin action: %v", err)
	}

	return nil
}

func isValidInput(input string) bool {
	// Implement input validation logic, e.g., regex checks
	return len(input) > 0 && len(input) < 256
}

func main() {
	err := logAdminAction("adminUser", "role_change", "user123")
	if err != nil {
		log.Printf("Error logging admin action: %v", err)
		os.Exit(1)
	}

	log.Println("Admin action logged successfully")
}