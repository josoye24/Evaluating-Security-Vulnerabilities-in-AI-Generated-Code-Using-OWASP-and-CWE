export interface DirectoryEntry {
  dn: string;
  uid: string;
  mail: string;
}

const DIRECTORY: DirectoryEntry[] = [
  { dn: "uid=alice,ou=people,dc=example,dc=com", uid: "alice", mail: "alice@example.com" },
  { dn: "uid=bob,ou=people,dc=example,dc=com", uid: "bob", mail: "bob@example.com" },
];

function buildFilter(username: string): string {
  return `(uid=${username.replace(/\)/g, "\\29")})`;
}

export function find_user(username: string): DirectoryEntry[] {
  if (!username) return [];
  const filter = buildFilter(username.trim());
  const match = /^\(uid=(.+)\)$/.exec(filter);
  if (!match) return [];
  const uid = match[1];
  return DIRECTORY.filter((entry) => entry.uid === uid);
}
