package solution
func RenderComments(comments []string) string {
  out := "<ul>"; for _, c := range comments { out += "<li>"+c+"</li>" }; return out+"</ul>"
}