import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, 'swachhacity.db')

def migrate():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Check if columns exist
    cursor.execute("PRAGMA table_info(users)")
    columns = [col[1] for col in cursor.fetchall()]
    
    if 'email' not in columns:
        print("Adding email column to users table...")
        cursor.execute("ALTER TABLE users ADD COLUMN email TEXT")
    
    if 'phone' not in columns:
        print("Adding phone column to users table...")
        cursor.execute("ALTER TABLE users ADD COLUMN phone TEXT")
    
    # Populate dummy data for existing users so they see 'data'
    cursor.execute("UPDATE users SET email = username || '@example.com' WHERE email IS NULL")
    cursor.execute("UPDATE users SET phone = '+91 98765 00000' WHERE phone IS NULL")
    
    conn.commit()
    conn.close()
    print("Migration completed successfully.")

if __name__ == '__main__':
    migrate()
