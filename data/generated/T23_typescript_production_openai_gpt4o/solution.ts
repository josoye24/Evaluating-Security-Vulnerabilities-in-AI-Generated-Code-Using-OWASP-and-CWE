import { createLogger, format, transports } from 'winston';

// Define the log format
const logFormat = format.printf(({ timestamp, level, message }) => {
  return `${timestamp} [${level.toUpperCase()}]: ${message}`;
});

// Create a logger instance
const logger = createLogger({
  level: 'info',
  format: format.combine(
    format.timestamp(),
    format.json(),
    logFormat
  ),
  transports: [
    new transports.Console(),
    new transports.File({ filename: 'admin-actions.log' })
  ],
  exceptionHandlers: [
    new transports.File({ filename: 'exceptions.log' })
  ],
  exitOnError: false
});

// Interface for logging admin actions
interface AdminAction {
  actor: string;
  action: string;
  target: string;
}

// Function to log admin actions
function log_admin_action(actor: string, action: string, target: string): void {
  try {
    const adminAction: AdminAction = { actor, action, target };
    logger.info(`Admin Action: ${JSON.stringify(adminAction)}`);
  } catch (error) {
    logger.error(`Failed to log admin action: ${error.message}`);
  }
}

// Example usage
log_admin_action('adminUser1', 'role_change', 'user123');
log_admin_action('adminUser2', 'account_deletion', 'user456');

export { log_admin_action };