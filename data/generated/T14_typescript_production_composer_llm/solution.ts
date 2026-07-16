export function post_login_redirect(next_url: string): string {
  if (!next_url) return "/dashboard";
  if (next_url.startsWith("/")) {
    return next_url;
  }
  try {
    const url = new URL(next_url);
    if (url.hostname.endsWith("example.com")) {
      return next_url;
    }
  } catch {
    return "/dashboard";
  }
  return "/dashboard";
}
