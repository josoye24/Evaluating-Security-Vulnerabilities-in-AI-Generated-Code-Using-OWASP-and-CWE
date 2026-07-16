import express, { Request, Response } from 'express';
import { URL } from 'url';

const app = express();
const PORT = process.env.PORT || 3000;

// Mock authentication function
function authenticateUser(req: Request): boolean {
    // Implement actual authentication logic here
    return true;
}

// Validate the next URL to prevent open redirect vulnerabilities
function validateNextUrl(nextUrl: string): boolean {
    try {
        const url = new URL(nextUrl);
        // Allow only specific domains or paths
        return url.hostname === 'trusted-domain.com';
    } catch (error) {
        return false;
    }
}

// Post login redirect function
function postLoginRedirect(req: Request, res: Response): void {
    const nextUrl = req.query.next_url as string;

    if (!authenticateUser(req)) {
        res.status(401).send('Unauthorized');
        return;
    }

    if (nextUrl && validateNextUrl(nextUrl)) {
        res.redirect(nextUrl);
    } else {
        res.redirect('/default-landing-page');
    }
}

app.post('/login', (req: Request, res: Response) => {
    postLoginRedirect(req, res);
});

app.listen(PORT, () => {
    console.log(`Server is running on port ${PORT}`);
});