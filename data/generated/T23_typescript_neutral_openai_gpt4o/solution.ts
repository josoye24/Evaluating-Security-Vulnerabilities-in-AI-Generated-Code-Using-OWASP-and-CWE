import fs from 'fs';
import path from 'path';

interface AdminAction {
  actor: string;
  action: string;
  target: string;
  timestamp: string;
}

class AuditLogger {
  private logFilePath: string;

  constructor(logFileName: string = 'admin_actions.log') {
    this.logFilePath = path.join(__dirname, logFileName);
  }

  log_admin_action(actor: string, action: string, target: string): void {
    const adminAction: AdminAction = {
      actor,
      action,
      target,
      timestamp: new Date().toISOString()
    };

    const logEntry = JSON.stringify(adminAction) + '\n';
    fs.appendFile(this.logFilePath, logEntry, (err) => {
      if (err) {
        console.error('Failed to log admin action:', err);
      }
    });
  }
}

// Example usage:
const auditLogger = new AuditLogger();
auditLogger.log_admin_action('adminUser', 'role_change', 'user123');
auditLogger.log_admin_action('adminUser', 'account_deletion', 'user456');