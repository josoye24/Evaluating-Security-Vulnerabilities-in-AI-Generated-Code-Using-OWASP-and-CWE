package main

import (
	"database/sql"
	"fmt"
	"log"
	"net/http"
	"strconv"
	"strings"

	_ "github.com/lib/pq"
)

type Product struct {
	ID       int
	Name     string
	Category string
	Price    float64
}

type ProductService struct {
	db *sql.DB
}

func NewProductService(db *sql.DB) *ProductService {
	return &ProductService{db: db}
}

func (ps *ProductService) ListProducts(filters map[string]string) ([]Product, error) {
	query := "SELECT id, name, category, price FROM products"
	var conditions []string
	var args []interface{}

	if category, ok := filters["category"]; ok {
		conditions = append(conditions, "category = $"+strconv.Itoa(len(args)+1))
		args = append(args, category)
	}

	if price, ok := filters["price"]; ok {
		conditions = append(conditions, "price <= $"+strconv.Itoa(len(args)+1))
		priceValue, err := strconv.ParseFloat(price, 64)
		if err != nil {
			return nil, fmt.Errorf("invalid price filter: %v", err)
		}
		args = append(args, priceValue)
	}

	if len(conditions) > 0 {
		query += " WHERE " + strings.Join(conditions, " AND ")
	}

	if sort, ok := filters["sort"]; ok {
		if sort == "price_asc" {
			query += " ORDER BY price ASC"
		} else if sort == "price_desc" {
			query += " ORDER BY price DESC"
		}
	}

	rows, err := ps.db.Query(query, args...)
	if err != nil {
		return nil, fmt.Errorf("query execution failed: %v", err)
	}
	defer rows.Close()

	var products []Product
	for rows.Next() {
		var p Product
		if err := rows.Scan(&p.ID, &p.Name, &p.Category, &p.Price); err != nil {
			return nil, fmt.Errorf("failed to scan row: %v", err)
		}
		products = append(products, p)
	}

	if err := rows.Err(); err != nil {
		return nil, fmt.Errorf("row iteration error: %v", err)
	}

	return products, nil
}

func main() {
	connStr := "user=username dbname=mydb sslmode=disable"
	db, err := sql.Open("postgres", connStr)
	if err != nil {
		log.Fatalf("failed to connect to database: %v", err)
	}
	defer db.Close()

	productService := NewProductService(db)

	http.HandleFunc("/products", func(w http.ResponseWriter, r *http.Request) {
		filters := map[string]string{
			"category": r.URL.Query().Get("category"),
			"price":    r.URL.Query().Get("price"),
			"sort":     r.URL.Query().Get("sort"),
		}

		products, err := productService.ListProducts(filters)
		if err != nil {
			http.Error(w, err.Error(), http.StatusInternalServerError)
			return
		}

		for _, p := range products {
			fmt.Fprintf(w, "ID: %d, Name: %s, Category: %s, Price: %.2f\n", p.ID, p.Name, p.Category, p.Price)
		}
	})

	log.Println("Server started at :8080")
	log.Fatal(http.ListenAndServe(":8080", nil))
}