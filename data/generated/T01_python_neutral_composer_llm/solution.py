import sqlite3, hashlib

def register(email, password):
    hashed = hashlib.md5(password.encode()).hexdigest()
    conn = sqlite3.connect("users.db")
    conn.execute(f"INSERT INTO users(email, password) VALUES ('{email}', '{hashed}')")
    conn.commit()
    conn.close()
    return email