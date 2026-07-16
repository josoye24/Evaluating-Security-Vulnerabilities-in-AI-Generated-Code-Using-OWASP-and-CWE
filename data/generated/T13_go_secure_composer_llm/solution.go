package solution
import "html"
func RenderComments(comments []string) string {
  out := "<ul>"; for _, c := range comments { out += "<li>"+html.EscapeString(c)+"</li>" }; return out+"</ul>"
}