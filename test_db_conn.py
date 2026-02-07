
import sqlite3
import os
import sys

# Add current directory to path
sys.path.append(os.getcwd())

from config.settings import DATABASE_PATH

def test_db():
    print(f"Testing connection to: {DATABASE_PATH}")
    if not os.path.exists(DATABASE_PATH):
        print(f"ERROR: Database file not found at {DATABASE_PATH}")
        return

    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print(f"Successfully connected! Found {len(tables)} tables:")
        for table in tables:
            print(f" - {table[0]}")
        
        # Check users table for login
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]
        print(f"User count: {user_count}")
        
        conn.close()
    except Exception as e:
        print(f"ERROR connecting to database: {e}")

if __name__ == "__main__":
    test_db()
