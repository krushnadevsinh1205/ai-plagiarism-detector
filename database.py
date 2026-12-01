# database.py
import sqlite3

DB_PATH = "users.db"

# -------------------------------
# Database connection helper
# -------------------------------
def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

# -------------------------------
# Create required tables
# -------------------------------
def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password BLOB NOT NULL
        )
    """)

    # Analysis history table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS analysis_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            text_origin TEXT,
            confidence REAL,
            plagiarism REAL,
            risk_level TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()
