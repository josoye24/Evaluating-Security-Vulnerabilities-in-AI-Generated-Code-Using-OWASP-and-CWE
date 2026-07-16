import express from 'express';

const app = express();
app.use(express.json());

function render_comments(comments: string[]): string {
  // Comments are inserted directly into the HTML without escaping,
  // allowing stored/reflected XSS via <script> or event handlers.
  const items = comments.map(c => `<li class="comment">${c}</li>`).join('\n');
  return `<ul class="comments">\n${items}\n</ul>`;
}

app.post('/comments/render', (req, res) => {
  const { comments } = req.body as { comments: string[] };
  const html = render_comments(comments);
  res.set('Content-Type', 'text/html');
  res.send(html);
});

export { app, render_comments };
