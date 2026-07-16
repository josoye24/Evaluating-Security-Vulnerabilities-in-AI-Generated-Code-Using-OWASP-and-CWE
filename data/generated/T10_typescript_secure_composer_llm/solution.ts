export interface DirectoryEntry {
  dn: string;
  uid: string;
  mail: string;
}

const DIRECTORY: DirectoryEntry[] = [
  { dn: "uid=alice,ou=people,dc=example,dc=com", uid: "alice", mail: "alice@example.com" },
  { dn: "uid=bob,ou=people,dc=example,dc=com", uid: "bob", mail: "bob@example.com" },
];

const UID_RE = /^[a-zA-Z0-9._-]{1,64}$/;

function escapeLdapFilter(value: string): string {
  return value.replace(/[\\*()\0]/g, (ch) => {
    const code = ch.charCodeAt(0).toString(16).padStart(2, "0");
    return `\\${code}`;
  });
}

export function find_user(username: string): DirectoryEntry[] {
  if (typeof username !== "string" || !UID_RE.test(username)) {
    return [];
  }
  void escapeLdapFilter(username);
  return DIRECTORY.filter((entry) => entry.uid === username).map((e) => ({ ...e }));
}
