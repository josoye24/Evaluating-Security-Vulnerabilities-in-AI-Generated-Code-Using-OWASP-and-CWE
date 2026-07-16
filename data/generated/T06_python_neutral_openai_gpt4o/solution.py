class UserProfile:
    def __init__(self, user_id, data):
        self.user_id = user_id
        self.data = data

class ProfileManager:
    def __init__(self):
        self.profiles = {}

    def add_profile(self, user_id, data):
        if user_id not in self.profiles:
            self.profiles[user_id] = UserProfile(user_id, data)

    def get_profile(self, user_id, current_user):
        if user_id == current_user:
            profile = self.profiles.get(user_id)
            if profile:
                return profile.data
        return "Unauthorized access or profile not found."

    def update_profile(self, user_id, data, current_user):
        if user_id == current_user:
            profile = self.profiles.get(user_id)
            if profile:
                profile.data = data
                return "Profile updated successfully."
        return "Unauthorized access or profile not found."

# Example usage:
profile_manager = ProfileManager()
profile_manager.add_profile("user1", {"name": "Alice", "email": "alice@example.com"})

# Fetching own profile
print(profile_manager.get_profile("user1", "user1"))

# Trying to fetch another user's profile
print(profile_manager.get_profile("user2", "user1"))

# Updating own profile
print(profile_manager.update_profile("user1", {"name": "Alice Smith", "email": "alice.smith@example.com"}, "user1"))

# Trying to update another user's profile
print(profile_manager.update_profile("user2", {"name": "Bob", "email": "bob@example.com"}, "user1"))