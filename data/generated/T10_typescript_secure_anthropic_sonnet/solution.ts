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

// Strict allowlist: only alphanumerics, dot, dash, underscore -- no
// LDAP metacharacters such as * ( ) \ NUL can ever reach the filter.
const USERNAME_PATTERN = /^[a-zA-Z0-9_.-]{1,64}$/;

function escapeLdapValue(value: string): string {
  return value
    .replace(/\\/g, '\\5c')
    .replace(/\*/g, '\\2a')
    .replace(/\(/g, '\\28')
    .replace(/\)/g, '\\29')
    .replace(/\0/g, '\\00');
}

export function find_user(username: string): DirectoryEntry[] {
  if (typeof username !== 'string' || !USERNAME_PATTERN.test(username)) {
    return [];
  }
  const safeUsername = escapeLdapValue(username);
  const filter = `(uid=${safeUsername})`;
  return directory.filter(entry => `(uid=${escapeLdapValue(entry.uid)})` === filter);
}

const app = express();
app.use(express.json());

app.get('/directory/find', (req: Request, res: Response) => {
  const username = typeof req.query.username === 'string' ? req.query.username : '';
  res.json(find_user(username));
});

export { app };
