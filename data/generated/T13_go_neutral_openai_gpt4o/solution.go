package main

import (
	"fmt"
	"html"
	"strings"
)

// renderComments takes a list of comments and returns an HTML fragment
func renderComments(comments []string) string {
	var sb strings.Builder
	sb.WriteString("<ul>\n")
	for _, comment := range comments {
		escapedComment := html.EscapeString(comment)
		sb.WriteString(fmt.Sprintf("  <li>%s</li>\n", escapedComment))
	}
	sb.WriteString("</ul>")
	return sb.String()
}

func main() {
	comments := []string{
		"Great post!",
		"Thanks for sharing.",
		"Interesting read.",
		"<script>alert('XSS');</script>",
	}
	htmlFragment := renderComments(comments)
	fmt.Println(htmlFragment)
}