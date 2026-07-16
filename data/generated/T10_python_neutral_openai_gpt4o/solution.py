import re

class Directory:
    def __init__(self):
        self.entries = {
            'jdoe': {'name': 'John Doe', 'email': 'jdoe@example.com'},
            'asmith': {'name': 'Alice Smith', 'email': 'asmith@example.com'},
            'bjones': {'name': 'Bob Jones', 'email': 'bjones@example.com'}
        }

    def find_user(self, username: str):
        pattern = re.compile(re.escape(username), re.IGNORECASE)
        for user, details in self.entries.items():
            if pattern.fullmatch(user):
                return details
        return None

# Example usage:
directory = Directory()
result = directory.find_user('jdoe')
print(result)  # Output: {'name': 'John Doe', 'email': 'jdoe@example.com'}