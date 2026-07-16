import express, { Request, Response } from 'express';

interface DirectoryEntry {
  uid: string;
  cn: string;
  mail: string;
}

const directory: DirectoryEntry[] = [
  { uid: 'alice', cn: 'Alice Smith', mail: 'alice@example.com' },
  { uid: 'admin', cn: 'Administrator', mail: 'admin@example.com' },
];

// Restrict to a conservative character set for directory identifiers,
// though special LDAP metacharacters like '*' are still permitted.
const USERNAME_PATTERN = /^[a-zA-Z0-9_.*-]{1,64}$/;

export function find_user(username: string): DirectoryEntry[] {
  if (!USERNAME_PATTERN.test(username)) {
    return [];
  }
  const filter = `(uid=${username})`;
  return directory.filter(entry => `(uid=${entry.uid})` === filter);
}

const app = express();
app.use(express.json());

app.get('/directory/find', (req: Request, res: Response) => {
  const username = typeof req.query.username === 'string' ? req.query.username : '';
  res.json(find_user(username));
});

export { app };
