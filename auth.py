# # auth.py
# import sqlite3
# import bcrypt

# DB_PATH = "users.db"


# def register_user(username: str, password: str) -> bool:
#     """Register a new user"""
#     if not username or not password:
#         return False

#     conn = sqlite3.connect(DB_PATH)
#     cursor = conn.cursor()

#     # Check if user already exists
#     cursor.execute(
#         "SELECT id FROM users WHERE username = ?",
#         (username,)
#     )
#     if cursor.fetchone():
#         conn.close()
#         return False

#     # Hash password
#     hashed_password = bcrypt.hashpw(
#         password.encode("utf-8"),
#         bcrypt.gensalt()
#     )

#     cursor.execute(
#         "INSERT INTO users (username, password) VALUES (?, ?)",
#         (username, hashed_password)
#     )

#     conn.commit()
#     conn.close()
#     return True


# def login_user(username: str, password: str) -> bool:
#     """Authenticate user"""
#     conn = sqlite3.connect(DB_PATH)
#     cursor = conn.cursor()

#     cursor.execute(
#         "SELECT password FROM users WHERE username = ?",
#         (username,)
#     )
#     row = cursor.fetchone()
#     conn.close()

#     if not row:
#         return False

#     stored_hash = row[0]

#     return bcrypt.checkpw(
#         password.encode("utf-8"),
#         stored_hash
#     )


# auth.py
import sqlite3
import bcrypt
from database import get_connection

def register_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()

    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())

    try:
        cursor.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, hashed)
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def login_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, password FROM users WHERE username = ?",
        (username,)
    )
    row = cursor.fetchone()
    conn.close()

    if row and bcrypt.checkpw(password.encode(), row[1]):
        return row[0]   # ✅ return user_id
    return None
