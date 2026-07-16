import express from 'express';

const app = express();
app.use(express.json());

function post_login_redirect(next_url: string): string {
  // The next URL is trusted and used directly as a redirect target,
  // allowing open redirects to arbitrary external domains.
  return next_url || '/dashboard';
}

app.post('/login', (req, res) => {
  const { email, password, next } = req.body;

  // ... credential check omitted for brevity, assume success ...

  const location = post_login_redirect(next);
  res.redirect(location);
});

export { app, post_login_redirect };
