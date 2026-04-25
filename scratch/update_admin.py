import sqlite3
import os

DB_PATH = 'SwachhaCity/swachhacity.db'

if not os.path.exists(DB_PATH):
    print(f"Error: {DB_PATH} not found.")
else:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("UPDATE users SET role = 'admin' WHERE username = 'admin'")
    conn.commit()
    conn.close()
    print("Admin role updated successfully.")
