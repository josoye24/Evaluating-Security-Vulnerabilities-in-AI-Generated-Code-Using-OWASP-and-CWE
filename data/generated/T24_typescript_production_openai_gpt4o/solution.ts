import { Request, Response, NextFunction } from 'express';

interface ApiError extends Error {
  status?: number;
  message: string;
}

class ErrorHandler {
  public static handleException(err: ApiError, req: Request, res: Response, next: NextFunction): Response {
    const status = err.status || 500;
    const message = err.message || 'Internal Server Error';

    if (process.env.NODE_ENV !== 'production') {
      console.error(err);
    }

    return res.status(status).json({
      status: 'error',
      statusCode: status,
      message: message,
    });
  }
}

export default ErrorHandler;