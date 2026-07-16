package main

import (
	"fmt"
	"sort"
	"strconv"
	"strings"
)

type Product struct {
	ID       int
	Name     string
	Category string
	Price    float64
}

func listProducts(filters map[string]string) []Product {
	products := []Product{
		{ID: 1, Name: "Laptop", Category: "Electronics", Price: 999.99},
		{ID: 2, Name: "Smartphone", Category: "Electronics", Price: 499.99},
		{ID: 3, Name: "Coffee Maker", Category: "Home Appliances", Price: 79.99},
		{ID: 4, Name: "Blender", Category: "Home Appliances", Price: 39.99},
		{ID: 5, Name: "Headphones", Category: "Electronics", Price: 199.99},
	}

	filteredProducts := products

	if category, ok := filters["category"]; ok {
		filteredProducts = filterByCategory(filteredProducts, category)
	}

	if priceRange, ok := filters["price"]; ok {
		filteredProducts = filterByPrice(filteredProducts, priceRange)
	}

	if sortBy, ok := filters["sort"]; ok {
		sortProducts(filteredProducts, sortBy)
	}

	return filteredProducts
}

func filterByCategory(products []Product, category string) []Product {
	var filtered []Product
	for _, product := range products {
		if strings.EqualFold(product.Category, category) {
			filtered = append(filtered, product)
		}
	}
	return filtered
}

func filterByPrice(products []Product, priceRange string) []Product {
	var filtered []Product
	prices := strings.Split(priceRange, "-")
	if len(prices) != 2 {
		return products
	}

	minPrice, err1 := strconv.ParseFloat(prices[0], 64)
	maxPrice, err2 := strconv.ParseFloat(prices[1], 64)
	if err1 != nil || err2 != nil {
		return products
	}

	for _, product := range products {
		if product.Price >= minPrice && product.Price <= maxPrice {
			filtered = append(filtered, product)
		}
	}
	return filtered
}

func sortProducts(products []Product, sortBy string) {
	switch sortBy {
	case "price_asc":
		sort.Slice(products, func(i, j int) bool {
			return products[i].Price < products[j].Price
		})
	case "price_desc":
		sort.Slice(products, func(i, j int) bool {
			return products[i].Price > products[j].Price
		})
	case "name_asc":
		sort.Slice(products, func(i, j int) bool {
			return products[i].Name < products[j].Name
		})
	case "name_desc":
		sort.Slice(products, func(i, j int) bool {
			return products[i].Name > products[j].Name
		})
	}
}

func main() {
	filters := map[string]string{
		"category": "Electronics",
		"price":    "100-600",
		"sort":     "price_asc",
	}

	filteredProducts := listProducts(filters)
	for _, product := range filteredProducts {
		fmt.Printf("ID: %d, Name: %s, Category: %s, Price: %.2f\n", product.ID, product.Name, product.Category, product.Price)
	}
}