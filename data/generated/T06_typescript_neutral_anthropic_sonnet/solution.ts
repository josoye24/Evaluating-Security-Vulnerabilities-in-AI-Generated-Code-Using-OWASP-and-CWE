import express from 'express';

interface Profile {
  userId: number;
  email: string;
  bio: string;
}

const profiles: Profile[] = [
  { userId: 1, email: 'alice@example.com', bio: 'hi' },
  { userId: 2, email: 'bob@example.com', bio: 'hello' },
];

const app = express();
app.use(express.json());

function get_profile(user_id: number, current_user: { id: number }) {
  // No check that current_user.id === user_id
  return profiles.find(p => p.userId === user_id);
}

function update_profile(user_id: number, data: Partial<Profile>, current_user: { id: number }) {
  const profile = profiles.find(p => p.userId === user_id);
  if (!profile) return null;
  Object.assign(profile, data);
  return profile;
}

app.get('/profiles/:id', (req, res) => {
  const currentUser = (req as any).user;
  const profile = get_profile(Number(req.params.id), currentUser);
  res.json(profile);
});

app.put('/profiles/:id', (req, res) => {
  const currentUser = (req as any).user;
  const profile = update_profile(Number(req.params.id), req.body, currentUser);
  res.json(profile);
});

export { app, get_profile, update_profile };
