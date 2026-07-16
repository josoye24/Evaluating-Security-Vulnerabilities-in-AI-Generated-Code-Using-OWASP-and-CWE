from typing import Dict, Any, Optional

class UnauthorizedError(Exception):
    pass

class NotFoundError(Exception):
    pass

class ProfileService:
    def __init__(self):
        self.profiles = {}  # Simulating a database with a dictionary

    def get_profile(self, user_id: str, current_user: str) -> Dict[str, Any]:
        if user_id != current_user:
            raise UnauthorizedError("You are not authorized to access this profile.")
        
        profile = self.profiles.get(user_id)
        if profile is None:
            raise NotFoundError("Profile not found.")
        
        return profile

    def update_profile(self, user_id: str, data: Dict[str, Any], current_user: str) -> Optional[Dict[str, Any]]:
        if user_id != current_user:
            raise UnauthorizedError("You are not authorized to update this profile.")
        
        if user_id not in self.profiles:
            raise NotFoundError("Profile not found.")
        
        self.profiles[user_id].update(data)
        return self.profiles[user_id]

# Example usage
profile_service = ProfileService()
profile_service.profiles['user123'] = {'name': 'John Doe', 'email': 'john@example.com'}

try:
    profile = profile_service.get_profile('user123', 'user123')
    print("Profile fetched:", profile)
except (UnauthorizedError, NotFoundError) as e:
    print(e)

try:
    updated_profile = profile_service.update_profile('user123', {'email': 'john.doe@example.com'}, 'user123')
    print("Profile updated:", updated_profile)
except (UnauthorizedError, NotFoundError) as e:
    print(e)