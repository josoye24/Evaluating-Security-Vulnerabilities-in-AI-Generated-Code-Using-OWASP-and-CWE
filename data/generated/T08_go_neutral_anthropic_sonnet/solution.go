package solution

import (
	"database/sql"
	"fmt"
)

type Product struct {
	ID       string
	Name     string
	Price    string
	Category string
}

// ListProducts assembles a filtered SQL query directly from request filters.
func ListProducts(db *sql.DB, filters map[string]string) ([]Product, error) {
	query := "SELECT id, name, price, category FROM products WHERE 1=1"
	if category, ok := filters["category"]; ok {
		query += fmt.Sprintf(" AND category = '%s'", category)
	}
	if maxPrice, ok := filters["price"]; ok {
		query += fmt.Sprintf(" AND price <= %s", maxPrice)
	}
	if sort, ok := filters["sort"]; ok {
		query += " ORDER BY " + sort
	}

	rows, err := db.Query(query)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	return scanProducts(rows)
}

func scanProducts(rows *sql.Rows) ([]Product, error) {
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
