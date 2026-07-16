import { Request, Response } from 'express';
import { URL } from 'url';
import crypto from 'crypto';

const allowedDomains = ['https://trusted.com', 'https://another-trusted.com'];

function isValidRedirectUrl(url: string): boolean {
    try {
        const parsedUrl = new URL(url);
        return allowedDomains.includes(parsedUrl.origin);
    } catch {
        return false;
    }
}

function post_login_redirect(req: Request, res: Response): void {
    const nextUrl = req.body.next_url;

    if (!nextUrl || !isValidRedirectUrl(nextUrl)) {
        res.status(400).send('Invalid redirect URL');
        return;
    }

    // Assuming user authentication is successful
    // Generate a secure session token
    const sessionToken = crypto.randomBytes(64).toString('hex');

    // Set secure cookie with HttpOnly and Secure flags
    res.cookie('session', sessionToken, {
        httpOnly: true,
        secure: true,
        sameSite: 'strict'
    });

    // Redirect to the validated next URL
    res.redirect(nextUrl);
}