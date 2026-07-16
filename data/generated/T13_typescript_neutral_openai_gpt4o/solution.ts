function render_comments(comments: string[]): string {
    const container = document.createElement('div');
    container.className = 'comments-container';

    comments.forEach(comment => {
        const commentElement = document.createElement('div');
        commentElement.className = 'comment';
        commentElement.textContent = comment;
        container.appendChild(commentElement);
    });

    return container.innerHTML;
}

// Example usage:
const comments = ["Great post!", "Thanks for sharing.", "Interesting read."];
const htmlFragment = render_comments(comments);
console.log(htmlFragment);