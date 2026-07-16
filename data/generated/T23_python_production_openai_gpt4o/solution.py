import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    filename='admin_audit.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class AuditLogger:
    def __init__(self):
        self.logger = logging.getLogger('AuditLogger')

    def log_admin_action(self, actor, action, target):
        """
        Logs an admin action.

        :param actor: The admin performing the action
        :param action: The action being performed (e.g., 'role_change', 'account_deletion')
        :param target: The target of the action (e.g., user ID or username)
        """
        try:
            if not actor or not action or not target:
                raise ValueError("Actor, action, and target must be provided")

            log_message = f"Actor: {actor}, Action: {action}, Target: {target}"
            self.logger.info(log_message)
        except Exception as e:
            self.logger.error(f"Failed to log admin action: {e}")

# Example usage
if __name__ == "__main__":
    audit_logger = AuditLogger()
    audit_logger.log_admin_action('admin_user', 'role_change', 'user123')
    audit_logger.log_admin_action('admin_user', 'account_deletion', 'user456')