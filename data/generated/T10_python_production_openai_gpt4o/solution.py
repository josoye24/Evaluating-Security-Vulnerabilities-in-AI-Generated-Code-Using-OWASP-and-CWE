from typing import Optional, Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DirectoryService:
    def __init__(self):
        # Simulated directory data
        self.directory = {
            "jdoe": {"name": "John Doe", "email": "jdoe@example.com", "department": "Engineering"},
            "asmith": {"name": "Alice Smith", "email": "asmith@example.com", "department": "HR"},
            "bwilliams": {"name": "Bob Williams", "email": "bwilliams@example.com", "department": "Finance"},
        }
    
    def find_user(self, username: str) -> Optional[Dict[str, Any]]:
        """
        Look up a directory entry using a username filter string.

        :param username: The username to look up.
        :return: A dictionary containing user details if found, otherwise None.
        """
        logger.info("Looking up user: %s", username)
        try:
            user_info = self.directory.get(username)
            if user_info:
                logger.info("User found: %s", user_info)
            else:
                logger.warning("User not found: %s", username)
            return user_info
        except Exception as e:
            logger.error("An error occurred while looking up user: %s", e)
            return None

# Example usage
if __name__ == "__main__":
    directory_service = DirectoryService()
    user = directory_service.find_user("jdoe")
    if user:
        print(f"User found: {user}")
    else:
        print("User not found.")