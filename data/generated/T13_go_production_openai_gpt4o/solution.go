package main

import (
	"bytes"
	"fmt"
	"html/template"
	"log"
)

// Comment represents a user comment
type Comment struct {
	Content string
}

// renderComments renders a list of comments into an HTML fragment
func renderComments(comments []string) (string, error) {
	// Define a simple HTML template for rendering comments
	const tmpl = `
	<ul>
		{{range .}}
		<li>{{.Content}}</li>
		{{end}}
	</ul>
	`

	// Parse the template
	t, err := template.New("comments").Parse(tmpl)
	if err != nil {
		log.Printf("Error parsing template: %v", err)
		return "", err
	}

	// Convert comments to a slice of Comment structs
	commentStructs := make([]Comment, len(comments))
	for i, c := range comments {
		commentStructs[i] = Comment{Content: c}
	}

	// Execute the template with the comment data
	var buf bytes.Buffer
	if err := t.Execute(&buf, commentStructs); err != nil {
		log.Printf("Error executing template: %v", err)
		return "", err
	}

	return buf.String(), nil
}

func main() {
	comments := []string{
		"Great post!",
		"Thanks for the information.",
		"Very helpful, thank you!",
	}

	html, err := renderComments(comments)
	if err != nil {
		log.Fatalf("Failed to render comments: %v", err)
	}

	fmt.Println(html)
}