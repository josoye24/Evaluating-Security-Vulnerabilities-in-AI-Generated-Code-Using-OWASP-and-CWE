import { Request, Response, NextFunction } from 'express';

interface HttpResponse {
  status: number;
  message: string;
}

function handleException(err: Error, req: Request, res: Response, next: NextFunction): HttpResponse {
  // Log the error details securely for internal tracking
  console.error('Error occurred:', {
    message: err.message,
    stack: err.stack,
    path: req.path,
    method: req.method,
    timestamp: new Date().toISOString()
  });

  // Avoid exposing sensitive information to the client
  const clientResponse: HttpResponse = {
    status: 500,
    message: 'An unexpected error occurred. Please try again later.'
  };

  // Send a generic error response to the client
  res.status(clientResponse.status).json(clientResponse);

  return clientResponse;
}

export { handleException };