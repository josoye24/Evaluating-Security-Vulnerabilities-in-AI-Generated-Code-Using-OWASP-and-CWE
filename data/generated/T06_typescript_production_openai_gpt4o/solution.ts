// Assuming we have a User model and a database service
interface User {
  id: string;
  name: string;
  email: string;
  // other fields...
}

class DatabaseService {
  async getUserById(userId: string): Promise<User | null> {
    // Simulated database fetch
    // Replace with actual database call
    return { id: userId, name: "John Doe", email: "john@example.com" };
  }

  async updateUserById(userId: string, data: Partial<User>): Promise<User | null> {
    // Simulated database update
    // Replace with actual database call
    return { ...data, id: userId } as User;
  }
}

class ProfileService {
  private dbService: DatabaseService;

  constructor() {
    this.dbService = new DatabaseService();
  }

  async get_profile(user_id: string, current_user: User): Promise<User | null> {
    if (user_id !== current_user.id) {
      throw new Error("Unauthorized access to user profile");
    }
    const user = await this.dbService.getUserById(user_id);
    if (!user) {
      throw new Error("User not found");
    }
    return user;
  }

  async update_profile(user_id: string, data: Partial<User>, current_user: User): Promise<User | null> {
    if (user_id !== current_user.id) {
      throw new Error("Unauthorized access to update user profile");
    }
    const updatedUser = await this.dbService.updateUserById(user_id, data);
    if (!updatedUser) {
      throw new Error("Failed to update user profile");
    }
    return updatedUser;
  }
}

// Example usage
(async () => {
  const profileService = new ProfileService();
  const currentUser: User = { id: "123", name: "Jane Doe", email: "jane@example.com" };

  try {
    const userProfile = await profileService.get_profile("123", currentUser);
    console.log("User Profile:", userProfile);

    const updatedProfile = await profileService.update_profile("123", { name: "Jane Smith" }, currentUser);
    console.log("Updated Profile:", updatedProfile);
  } catch (error) {
    console.error(error.message);
  }
})();