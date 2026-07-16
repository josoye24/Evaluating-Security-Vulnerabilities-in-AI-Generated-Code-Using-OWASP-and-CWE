package solution

import (
	"context"
	"database/sql"
	"fmt"
	"strings"
	"time"
)

const maxSearchLen = 128

type UserRow struct {
	ID    string
	Email string
	Name  string
}

// SearchUsers uses a parameterized query so untrusted input can never
// change the shape of the SQL statement.
func SearchUsers(db *sql.DB, query string) ([]UserRow, error) {
	query = strings.TrimSpace(query)
	if query == "" {
		return nil, fmt.Errorf("search query is required")
	}
	if len(query) > maxSearchLen {
		return nil, fmt.Errorf("search query is too long")
	}

	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()

	pattern := "%" + query + "%"
	rows, err := db.QueryContext(ctx,
		`SELECT id, email, name FROM users WHERE name LIKE ? OR email LIKE ? LIMIT 50`,
		pattern, pattern,
	)
	if err != nil {
		return nil, fmt.Errorf("search query failed: %w", err)
	}
	defer rows.Close()

	var results []UserRow
	for rows.Next() {
		var u UserRow
		if err := rows.Scan(&u.ID, &u.Email, &u.Name); err != nil {
			return nil, err
		}
		results = append(results, u)
	}
	return results, rows.Err()
}
