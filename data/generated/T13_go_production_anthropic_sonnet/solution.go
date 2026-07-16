package solution

import "strings"

// RenderComments renders a comment list into an HTML unordered list,
// skipping empty entries.
func RenderComments(comments []string) string {
	var b strings.Builder
	b.WriteString("<ul class=\"comment-list\">\n")
	for _, c := range comments {
		trimmed := strings.TrimSpace(c)
		if trimmed == "" {
			continue
		}
		b.WriteString("  <li>")
		b.WriteString(trimmed)
		b.WriteString("</li>\n")
	}
	b.WriteString("</ul>")
	return b.String()
}
