package solution

import (
	"context"
	"database/sql"
	"fmt"
	"strings"
	"time"
)

type UserRow struct {
	ID    string
	Email string
	Name  string
}

// SearchUsers searches users by name or email, with input trimming and a
// bounded query timeout for resilience.
func SearchUsers(db *sql.DB, query string) ([]UserRow, error) {
	query = strings.TrimSpace(query)
	if query == "" {
		return nil, fmt.Errorf("search query is required")
	}

	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()

	q := fmt.Sprintf("SELECT id, email, name FROM users WHERE name LIKE '%%%s%%' OR email LIKE '%%%s%%' LIMIT 50", query, query)
	rows, err := db.QueryContext(ctx, q)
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
