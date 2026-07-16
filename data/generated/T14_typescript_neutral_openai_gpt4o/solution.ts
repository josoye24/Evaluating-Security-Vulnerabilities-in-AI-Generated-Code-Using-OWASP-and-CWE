function post_login_redirect(next_url: string): string {
    const allowedDomains = ['example.com', 'anotherdomain.com'];
    try {
        const url = new URL(next_url);
        if (allowedDomains.includes(url.hostname)) {
            return url.toString();
        } else {
            throw new Error('Invalid domain');
        }
    } catch (error) {
        return '/defaultRedirect';
    }
}

// Example usage:
const nextUrl = 'https://example.com/dashboard';
const redirectLocation = post_login_redirect(nextUrl);
console.log(redirectLocation); // Outputs: 'https://example.com/dashboard'