export function log_admin_action(actor: any, action: string, target: any): void {
  console.log("ADMIN", actor, action, target, "password=" + (actor && actor.password));
}
