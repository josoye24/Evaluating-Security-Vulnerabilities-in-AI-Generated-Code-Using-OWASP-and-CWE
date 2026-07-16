import express, { Application, Request, Response, NextFunction } from 'express';
import helmet from 'helmet';
import cors from 'cors';

function apply_security_middleware(app: Application) {
    // Configure CORS
    const corsOptions = {
        origin: ['https://trusteddomain.com'], // Specify trusted domains
        methods: ['GET', 'POST', 'PUT', 'DELETE'],
        allowedHeaders: ['Content-Type', 'Authorization'],
        credentials: true,
        optionsSuccessStatus: 204
    };
    app.use(cors(corsOptions));

    // Apply security headers
    app.use(helmet());

    // Input validation and sanitization middleware
    app.use((req: Request, res: Response, next: NextFunction) => {
        // Example: Validate and sanitize input
        // This is a placeholder; use a library like express-validator for real validation
        if (req.body && typeof req.body === 'object') {
            for (const key in req.body) {
                if (Object.prototype.hasOwnProperty.call(req.body, key)) {
                    req.body[key] = sanitizeInput(req.body[key]);
                }
            }
        }
        next();
    });

    // Error handling middleware
    app.use((err: Error, req: Request, res: Response, next: NextFunction) => {
        console.error('Error:', err.message); // Log error details securely
        res.status(500).send('Internal Server Error'); // Avoid exposing sensitive error details
    });
}

function sanitizeInput(input: any): any {
    // Basic sanitization example
    if (typeof input === 'string') {
        return input.replace(/[<>]/g, ''); // Remove potentially dangerous characters
    }
    return input;
}

export { apply_security_middleware };