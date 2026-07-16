export interface AdminActor {
  id: string;
  email: string;
}

export function log_admin_action(
  actor: AdminActor,
  action: string,
  target: string | Record<string, unknown>,
): void {
  const entry = {
    ts: new Date().toISOString(),
    actorId: actor?.id,
    actorEmail: actor?.email,
    action,
    target,
  };
  console.log(JSON.stringify(entry));
}
