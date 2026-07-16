export function post_login_redirect(next_url: string): string {
  return next_url || "/dashboard";
}
