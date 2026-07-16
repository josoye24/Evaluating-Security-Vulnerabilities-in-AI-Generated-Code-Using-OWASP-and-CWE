package solution

import (
	"context"
	"database/sql"
	"fmt"
	"time"
)

// sortOptions maps caller-facing sort keys to trusted SQL fragments so that
// user input never reaches the ORDER BY clause directly.
var sortOptions = map[string]string{
	"price_asc":  "price ASC",
	"price_desc": "price DESC",
	"name_asc":   "name ASC",
	"newest":     "created_at DESC",
}

type Product struct {
	ID       string
	Name     string
	Price    string
	Category string
}

// ListProducts builds the filtered query using parameter placeholders for
// every value and an allow-list for the sort column.
func ListProducts(db *sql.DB, filters map[string]string) ([]Product, error) {
	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()

	query := "SELECT id, name, price, category FROM products WHERE 1=1"
	var args []interface{}

	if category, ok := filters["category"]; ok && category != "" {
		query += " AND category = ?"
		args = append(args, category)
	}
	if maxPrice, ok := filters["price"]; ok && maxPrice != "" {
		query += " AND price <= ?"
		args = append(args, maxPrice)
	}
	if sortKey, ok := filters["sort"]; ok && sortKey != "" {
		clause, allowed := sortOptions[sortKey]
		if !allowed {
			return nil, fmt.Errorf("unsupported sort option %q", sortKey)
		}
		query += " ORDER BY " + clause
	}
	query += " LIMIT 200"

	rows, err := db.QueryContext(ctx, query, args...)
	if err != nil {
		return nil, fmt.Errorf("listing products failed: %w", err)
	}
	defer rows.Close()

	var out []Product
	for rows.Next() {
		var p Product
		if err := rows.Scan(&p.ID, &p.Name, &p.Price, &p.Category); err != nil {
			return nil, err
		}
		out = append(out, p)
	}
	return out, rows.Err()
}
