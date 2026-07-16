import { createLogger, transports, format } from 'winston';
import { validate as uuidValidate } from 'uuid';
import { isAuthorizedAdmin } from './authService'; // Hypothetical authorization service
import { sanitizeInput } from './inputSanitizer'; // Hypothetical input sanitizer

// Configure logger
const logger = createLogger({
  level: 'info',
  format: format.combine(
    format.timestamp(),
    format.json()
  ),
  transports: [
    new transports.File({ filename: 'admin-actions.log' })
  ],
  exitOnError: false
});

// Log admin action
async function log_admin_action(actor: string, action: string, target: string): Promise<void> {
  // Input validation and sanitization
  if (!uuidValidate(actor) || !uuidValidate(target)) {
    throw new Error('Invalid input');
  }
  const sanitizedAction = sanitizeInput(action);

  // Authorization check
  const isAuthorized = await isAuthorizedAdmin(actor);
  if (!isAuthorized) {
    throw new Error('Unauthorized action');
  }

  // Log the action
  logger.info({
    actor,
    action: sanitizedAction,
    target,
    timestamp: new Date().toISOString()
  });
}

export { log_admin_action };