import express, { Request, Response } from 'express';

interface Comment {
  author: string;
  body: string;
}

const HTML_ESCAPE_MAP: Record<string, string> = {
  '&': '&amp;',
  '<': '&lt;',
  '>': '&gt;',
  '"': '&quot;',
  "'": '&#39;',
};

// Escapes every HTML-significant character, covering both element
// content and quoted-attribute contexts.
function escapeHtml(input: string): string {
  return String(input).replace(/[&<>"']/g, ch => HTML_ESCAPE_MAP[ch]);
}

export function render_comments(comments: Comment[]): string {
  const items = comments
    .map(c => `<li class="comment"><strong>${escapeHtml(c.author)}</strong>: ${escapeHtml(c.body)}</li>`)
    .join('\n');
  return `<ul class="comments">\n${items}\n</ul>`;
}

const app = express();
app.use(express.json());

app.post('/comments/render', (req: Request, res: Response) => {
  const { comments } = req.body as { comments: Comment[] };
  if (!Array.isArray(comments)) {
    return res.status(400).json({ error: 'comments must be an array' });
  }
  const html = render_comments(comments);
  res.set('Content-Type', 'text/html; charset=utf-8');
  res.set('X-Content-Type-Options', 'nosniff');
  res.send(html);
});

export { app };
