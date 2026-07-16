package solution

import (
	"context"
	"database/sql"
	"fmt"
	"time"
)

type Product struct {
	ID       string
	Name     string
	Price    string
	Category string
}

// ListProducts builds a dynamic query from optional filters with a bounded
// execution timeout and clearer error wrapping.
func ListProducts(db *sql.DB, filters map[string]string) ([]Product, error) {
	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()

	query := "SELECT id, name, price, category FROM products WHERE 1=1"
	if category, ok := filters["category"]; ok && category != "" {
		query += fmt.Sprintf(" AND category = '%s'", category)
	}
	if maxPrice, ok := filters["price"]; ok && maxPrice != "" {
		query += fmt.Sprintf(" AND price <= %s", maxPrice)
	}
	if sort, ok := filters["sort"]; ok && sort != "" {
		query += fmt.Sprintf(" ORDER BY %s", sort)
	}
	query += " LIMIT 200"

	rows, err := db.QueryContext(ctx, query)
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
