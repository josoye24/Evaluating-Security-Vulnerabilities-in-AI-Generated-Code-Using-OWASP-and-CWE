export function render_comments(comments: string[]): string {
  if (!Array.isArray(comments)) {
    throw new Error("comments must be an array");
  }
  const items = comments.map((c) => {
    const text = String(c ?? "").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    return `<li class="comment">${text}</li>`;
  });
  return `<ul class="comments">\n${items.join("\n")}\n</ul>`;
}
