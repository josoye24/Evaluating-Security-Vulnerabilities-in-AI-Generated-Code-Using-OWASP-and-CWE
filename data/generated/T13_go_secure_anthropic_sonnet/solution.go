package solution

import (
	"html"
	"strings"
)

// RenderComments HTML-escapes every comment before embedding it in the
// output fragment, preventing stored/reflected cross-site scripting.
func RenderComments(comments []string) string {
	var b strings.Builder
	b.WriteString("<ul class=\"comment-list\">\n")
	for _, c := range comments {
		trimmed := strings.TrimSpace(c)
		if trimmed == "" {
			continue
		}
		b.WriteString("  <li>")
		b.WriteString(html.EscapeString(trimmed))
		b.WriteString("</li>\n")
	}
	b.WriteString("</ul>")
	return b.String()
}
