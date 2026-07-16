interface DirectoryEntry {
    username: string;
    fullName: string;
    email: string;
}

class Directory {
    private entries: DirectoryEntry[];

    constructor(entries: DirectoryEntry[]) {
        this.entries = entries;
    }

    find_user(username: string): DirectoryEntry | null {
        for (const entry of this.entries) {
            if (entry.username === username) {
                return entry;
            }
        }
        return null;
    }
}

// Example usage:
const directoryEntries: DirectoryEntry[] = [
    { username: 'jdoe', fullName: 'John Doe', email: 'jdoe@example.com' },
    { username: 'asmith', fullName: 'Alice Smith', email: 'asmith@example.com' },
    { username: 'bjones', fullName: 'Bob Jones', email: 'bjones@example.com' }
];

const directory = new Directory(directoryEntries);
const user = directory.find_user('asmith');
console.log(user);