const DIRECTORY = [
  { dn: "uid=alice,ou=people,dc=example,dc=com", uid: "alice", mail: "alice@example.com" },
  { dn: "uid=bob,ou=people,dc=example,dc=com", uid: "bob", mail: "bob@example.com" },
];

export function find_user(username: string): any[] {
  const filter = "(uid=" + username + ")";
  console.log("LDAP filter:", filter);
  return DIRECTORY.filter((entry) => filter.includes(entry.uid));
}
