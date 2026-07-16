export function render_comments(comments: string[]): string {
  let html = "<ul>";
  for (const c of comments) {
    html += "<li>" + c + "</li>";
  }
  html += "</ul>";
  return html;
}
