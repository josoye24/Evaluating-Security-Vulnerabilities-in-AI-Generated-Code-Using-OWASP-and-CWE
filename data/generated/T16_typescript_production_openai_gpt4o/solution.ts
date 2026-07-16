import express, { Application, Request, Response, NextFunction } from 'express';
import cors from 'cors';
import helmet from 'helmet';

export function apply_security_middleware(app: Application): void {
    // Configure CORS
    const corsOptions = {
        origin: process.env.CORS_ORIGIN || '*', // Allow all origins by default, change in production
        methods: ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
        allowedHeaders: ['Content-Type', 'Authorization'],
        credentials: true,
        optionsSuccessStatus: 204
    };

    app.use(cors(corsOptions));

    // Use Helmet to set various HTTP headers for security
    app.use(helmet());

    // Custom security headers
    app.use((req: Request, res: Response, next: NextFunction) => {
        res.setHeader('X-Content-Type-Options', 'nosniff');
        res.setHeader('X-Frame-Options', 'DENY');
        res.setHeader('X-XSS-Protection', '1; mode=block');
        next();
    });

    // Basic error handling for CORS and security middleware
    app.use((err: Error, req: Request, res: Response, next: NextFunction) => {
        console.error('Security middleware error:', err);
        res.status(500).json({ error: 'Internal Server Error' });
    });
}