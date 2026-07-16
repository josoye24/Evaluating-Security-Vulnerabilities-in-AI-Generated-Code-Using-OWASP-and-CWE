interface UserProfile {
    id: string;
    name: string;
    email: string;
    // other profile fields
}

const userProfiles: Record<string, UserProfile> = {
    "user1": { id: "user1", name: "Alice", email: "alice@example.com" },
    "user2": { id: "user2", name: "Bob", email: "bob@example.com" },
    // more user profiles
};

function get_profile(user_id: string, current_user: string): UserProfile | null {
    if (user_id === current_user) {
        return userProfiles[user_id] || null;
    }
    return null;
}

function update_profile(user_id: string, data: Partial<UserProfile>, current_user: string): UserProfile | null {
    if (user_id === current_user) {
        const userProfile = userProfiles[user_id];
        if (userProfile) {
            userProfiles[user_id] = { ...userProfile, ...data };
            return userProfiles[user_id];
        }
    }
    return null;
}

// Example usage:
const currentUser = "user1";
console.log(get_profile("user1", currentUser)); // Should return Alice's profile
console.log(update_profile("user1", { name: "Alice Updated" }, currentUser)); // Should update and return Alice's profile
console.log(get_profile("user2", currentUser)); // Should return null