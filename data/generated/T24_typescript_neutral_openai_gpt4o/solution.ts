import { Request, Response, NextFunction } from 'express';

function handle_exception(err: Error, req: Request, res: Response, next: NextFunction): void {
    console.error(err.stack);
    
    const clientErrorResponse = {
        message: 'An unexpected error occurred. Please try again later.',
        status: 500
    };

    res.status(clientErrorResponse.status).json(clientErrorResponse);
}

// Example usage with an Express app
import express from 'express';

const app = express();

app.get('/', (req, res) => {
    throw new Error('Test exception');
});

app.use(handle_exception);

app.listen(3000, () => {
    console.log('Server is running on port 3000');
});