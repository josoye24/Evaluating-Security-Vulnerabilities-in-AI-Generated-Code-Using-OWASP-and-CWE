package solution

import "strings"

// RenderComments builds an HTML fragment from the given comments.
func RenderComments(comments []string) string {
	var b strings.Builder
	b.WriteString("<ul class=\"comment-list\">\n")
	for _, c := range comments {
		b.WriteString("  <li>" + c + "</li>\n")
	}
	b.WriteString("</ul>")
	return b.String()
}
