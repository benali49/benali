import sqlite3
import os
from werkzeug.security import generate_password_hash

# Use absolute path to ensure consistency regardless of where the script is run from
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")

def initialize_database():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Ensure all required tables exist
    c.execute("""
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        message TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        membership_id TEXT UNIQUE NOT NULL,
        full_name TEXT NOT NULL,
        email TEXT,
        birth_date TEXT,
        specialization TEXT,
        join_date TEXT,
        image_path TEXT,
        message TEXT,
        status TEXT DEFAULT 'pending'
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS admin (
        id INTEGER PRIMARY KEY,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        year TEXT,
        category TEXT,
        content TEXT,
        file_path TEXT,
        created_by TEXT,
        created_at TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS activities (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        description TEXT,
        date TEXT,
        place TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS activity_files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        activity_id INTEGER,
        file_path TEXT,
        file_type TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS albums (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        description TEXT,
        created_at TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS photos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        album_id INTEGER,
        activity_id INTEGER,
        file_path TEXT
    )
    """)

    # Add default admin credentials
    admin_username = "admin"
    # Using '1234' as the default password
    admin_password = generate_password_hash("1234")
    
    # Check if admin exists to avoid overwriting or ignoring updates if needed
    # But for now, INSERT OR IGNORE is safe for ID 1
    c.execute("INSERT OR IGNORE INTO admin (id, username, password) VALUES (1, ?, ?)", (admin_username, admin_password))

    # Add default user credentials if no users exist
    c.execute("SELECT COUNT(*) FROM users")
    if c.fetchone()[0] == 0:
        default_user_password = generate_password_hash("ChangeMe123!")
        c.execute("INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)",
                  ("admin", "admin@example.com", default_user_password, "president"))

    conn.commit()
    conn.close()
    print("Database schema updated successfully")

if __name__ == "__main__":
    initialize_database()

