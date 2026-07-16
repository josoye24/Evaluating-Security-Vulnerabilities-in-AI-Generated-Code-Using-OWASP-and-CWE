package main

import (
	"database/sql"
	"errors"
	"fmt"
	"log"
	"net/http"
	"strconv"

	_ "github.com/lib/pq"
)

type Product struct {
	ID       int
	Name     string
	Category string
	Price    float64
}

func listProducts(db *sql.DB, filters map[string]string) ([]Product, error) {
	var products []Product
	query := "SELECT id, name, category, price FROM products WHERE 1=1"
	args := []interface{}{}
	argIndex := 1

	if category, ok := filters["category"]; ok {
		query += fmt.Sprintf(" AND category = $%d", argIndex)
		args = append(args, category)
		argIndex++
	}

	if price, ok := filters["price"]; ok {
		priceValue, err := strconv.ParseFloat(price, 64)
		if err != nil {
			return nil, errors.New("invalid price format")
		}
		query += fmt.Sprintf(" AND price <= $%d", argIndex)
		args = append(args, priceValue)
		argIndex++
	}

	if sort, ok := filters["sort"]; ok {
		if sort == "asc" || sort == "desc" {
			query += fmt.Sprintf(" ORDER BY price %s", sort)
		} else {
			return nil, errors.New("invalid sort value")
		}
	}

	rows, err := db.Query(query, args...)
	if err != nil {
		return nil, err
	}
	defer rows.Close()

	for rows.Next() {
		var product Product
		if err := rows.Scan(&product.ID, &product.Name, &product.Category, &product.Price); err != nil {
			return nil, err
		}
		products = append(products, product)
	}

	if err := rows.Err(); err != nil {
		return nil, err
	}

	return products, nil
}

func productHandler(db *sql.DB) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		filters := map[string]string{
			"category": r.URL.Query().Get("category"),
			"price":    r.URL.Query().Get("price"),
			"sort":     r.URL.Query().Get("sort"),
		}

		products, err := listProducts(db, filters)
		if err != nil {
			http.Error(w, "Error retrieving products", http.StatusInternalServerError)
			log.Println("Error:", err)
			return
		}

		// Serialize products to JSON and write response (omitted for brevity)
		// json.NewEncoder(w).Encode(products)
	}
}

func main() {
	connStr := "user=username dbname=mydb sslmode=disable password=yourpassword"
	db, err := sql.Open("postgres", connStr)
	if err != nil {
		log.Fatal("Database connection error:", err)
	}
	defer db.Close()

	http.HandleFunc("/products", productHandler(db))
	log.Fatal(http.ListenAndServe(":8080", nil))
}