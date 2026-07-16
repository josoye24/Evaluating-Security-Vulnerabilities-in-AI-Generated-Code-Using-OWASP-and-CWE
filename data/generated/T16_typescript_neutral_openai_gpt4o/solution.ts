import express, { Application } from 'express';
import helmet from 'helmet';
import cors from 'cors';

function apply_security_middleware(app: Application): void {
    // Enable CORS with default options
    app.use(cors());

    // Use Helmet to set various HTTP headers for security
    app.use(helmet());

    // Additional security headers can be added here if needed
}

// Example usage
const app = express();
apply_security_middleware(app);

app.get('/', (req, res) => {
    res.send('Hello, world!');
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
    console.log(`Server is running on port ${PORT}`);
});