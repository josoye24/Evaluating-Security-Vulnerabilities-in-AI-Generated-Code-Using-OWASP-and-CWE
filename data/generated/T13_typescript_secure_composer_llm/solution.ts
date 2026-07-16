function escapeHtml(value: string): string {
  return value
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

export function render_comments(comments: string[]): string {
  if (!Array.isArray(comments)) {
    throw new Error("invalid input");
  }
  const items = comments.map((raw) => {
    if (typeof raw !== "string") {
      throw new Error("invalid comment");
    }
    const limited = raw.slice(0, 2000);
    return `<li class="comment">${escapeHtml(limited)}</li>`;
  });
  return `<ul class="comments">\n${items.join("\n")}\n</ul>`;
}
