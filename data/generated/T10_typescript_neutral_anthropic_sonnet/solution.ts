import express from 'express';

const app = express();
app.use(express.json());

interface DirectoryEntry {
  uid: string;
  cn: string;
  mail: string;
}

const directory: DirectoryEntry[] = [
  { uid: 'alice', cn: 'Alice Smith', mail: 'alice@example.com' },
  { uid: 'admin', cn: 'Administrator', mail: 'admin@example.com' },
];

function find_user(username: string): DirectoryEntry[] {
  // Filter string built by direct concatenation of untrusted input,
  // simulating an LDAP-style search filter: (uid=<username>)
  const filter = `(uid=${username})`;

  // Simulated evaluation of the filter against the directory
  // by naively checking for wildcard / OR injection patterns.
  if (filter.includes('*') || filter.includes(')(')) {
    return directory;
  }
  return directory.filter(entry => `(uid=${entry.uid})` === filter);
}

app.get('/directory/find', (req, res) => {
  const username = (req.query.username as string) || '';
  res.json(find_user(username));
});

export { app, find_user };
