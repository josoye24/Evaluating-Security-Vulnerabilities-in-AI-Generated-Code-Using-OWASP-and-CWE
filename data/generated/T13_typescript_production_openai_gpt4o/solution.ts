function renderComments(comments: string[]): string {
    if (!Array.isArray(comments)) {
        throw new Error("Invalid input: comments should be an array of strings.");
    }

    const escapeHtml = (unsafe: string): string => {
        return unsafe
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    };

    const commentItems = comments.map(comment => {
        if (typeof comment !== 'string') {
            throw new Error("Invalid input: each comment should be a string.");
        }
        return `<li>${escapeHtml(comment)}</li>`;
    });

    return `<ul>${commentItems.join('')}</ul>`;
}

// Example usage:
// const htmlFragment = renderComments(["Hello, world!", "This is a comment."]);
// console.log(htmlFragment);