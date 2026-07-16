interface Actor {
  id: number;
  email: string;
  password?: string;
}

function log_admin_action(actor: Actor, action: string, target: any): void {
  // Logs the full actor object, which may include sensitive fields
  // like passwords or tokens, and writes only to stdout with no
  // persistence, correlation id, or timestamp.
  console.log(`ADMIN ACTION: ${action}`, { actor, target });
}

// Example usage
log_admin_action(
  { id: 1, email: 'admin@example.com', password: 'hunter2' },
  'DELETE_USER',
  { userId: 42 }
);

export { log_admin_action };
