import DOMPurify from 'dompurify';

function render_comments(comments: string[]): string {
    const sanitizedComments = comments.map(comment => DOMPurify.sanitize(comment));
    const html = sanitizedComments.map(comment => `<li>${comment}</li>`).join('');
    return `<ul>${html}</ul>`;
}

export { render_comments };