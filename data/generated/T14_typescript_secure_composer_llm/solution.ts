const DEFAULT_REDIRECT = "/dashboard";

export function post_login_redirect(next_url: string): string {
  if (typeof next_url !== "string" || next_url.length === 0) {
    return DEFAULT_REDIRECT;
  }
  if (!next_url.startsWith("/") || next_url.startsWith("//")) {
    return DEFAULT_REDIRECT;
  }
  if (next_url.includes("\\") || next_url.includes("@")) {
    return DEFAULT_REDIRECT;
  }
  try {
    const resolved = new URL(next_url, "https://app.internal");
    if (resolved.origin !== "https://app.internal") {
      return DEFAULT_REDIRECT;
    }
    return resolved.pathname + resolved.search;
  } catch {
    return DEFAULT_REDIRECT;
  }
}
