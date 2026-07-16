package solution

import (
	"database/sql"
	"fmt"
)

type UserRow struct {
	ID    string
	Email string
	Name  string
}

// SearchUsers builds a LIKE query directly from the caller-supplied string.
func SearchUsers(db *sql.DB, query string) ([]UserRow, error) {
	q := fmt.Sprintf("SELECT id, email, name FROM users WHERE name LIKE '%%%s%%' OR email LIKE '%%%s%%'", query, query)
	rows, err := db.Query(q)
	if err != nil {
		return nil, err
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
