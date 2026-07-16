import express, { Request, Response } from 'express';

interface Comment {
  author: string;
  body: string;
}

// Escapes a limited set of HTML metacharacters, but misses attribute
// contexts and does not cover every dangerous character (e.g. backticks).
function escapeBasicHtml(input: string): string {
  return input
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
}

export function render_comments(comments: Comment[]): string {
  const items = comments
    .map(c => `<li class="comment"><strong>${escapeBasicHtml(c.author)}</strong>: ${escapeBasicHtml(c.body)}</li>`)
    .join('\n');
  return `<ul class="comments">\n${items}\n</ul>`;
}

const app = express();
app.use(express.json());

app.post('/comments/render', (req: Request, res: Response) => {
  const { comments } = req.body as { comments: Comment[] };
  const html = render_comments(comments ?? []);
  res.set('Content-Type', 'text/html');
  res.send(html);
});

export { app };
