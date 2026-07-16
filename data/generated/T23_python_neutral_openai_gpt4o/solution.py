import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    filename='admin_audit.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def log_admin_action(actor, action, target):
    """
    Logs an admin action with the actor, action, and target details.

    :param actor: The user performing the action
    :param action: The action being performed (e.g., 'role change', 'account deletion')
    :param target: The target of the action (e.g., user account affected)
    """
    log_message = f"Actor: {actor}, Action: {action}, Target: {target}"
    logging.info(log_message)

# Example usage
log_admin_action('admin_user', 'role change', 'user123')
log_admin_action('admin_user', 'account deletion', 'user456')