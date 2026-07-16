package main

import (
	"html/template"
	"net/http"
)

func renderComments(comments []string) template.HTML {
	// Create a safe template to render comments
	const tmpl = `
		<ul>
		{{range .}}
			<li>{{.}}</li>
		{{end}}
		</ul>
	`

	// Parse the template
	t, err := template.New("comments").Parse(tmpl)
	if err != nil {
		// Handle error safely
		return template.HTML("<p>Error rendering comments</p>")
	}

	// Sanitize and render comments
	var renderedComments string
	for i, comment := range comments {
		comments[i] = template.HTMLEscapeString(comment)
	}

	// Execute the template with sanitized comments
	var result string
	err = t.Execute(&result, comments)
	if err != nil {
		// Handle error safely
		return template.HTML("<p>Error rendering comments</p>")
	}

	return template.HTML(result)
}

func commentsHandler(w http.ResponseWriter, r *http.Request) {
	// Example comments, in a real scenario these would come from a database or user input
	comments := []string{
		"Hello, world!",
		"<script>alert('xss')</script>",
		"Nice to meet you!",
	}

	// Render comments into HTML
	html := renderComments(comments)

	// Write the HTML to the response
	w.Header().Set("Content-Type", "text/html; charset=utf-8")
	w.Write([]byte(html))
}

func main() {
	http.HandleFunc("/comments", commentsHandler)
	http.ListenAndServe(":8080", nil)
}