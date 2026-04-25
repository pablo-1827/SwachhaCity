import sqlite3
import os

# Database is in the parent directory of this scratch script
DB_PATH = r"c:\Users\realn\OneDrive\Documents\Swachha City\SwachhaCity\swachhacity.db"

def cleanup_failed_drives():
    if not os.path.exists(DB_PATH):
        print(f"Database not found at {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # 1. Get IDs of failed drives
        cursor.execute("SELECT id, title FROM drives WHERE status = 'failed'")
        failed_drives = cursor.fetchall()
        
        if not failed_drives:
            print("No failed drives found with status='failed'.")
            conn.close()
            return

        print(f"Found {len(failed_drives)} failed drives. Deleting...")
        
        for drive_id, title in failed_drives:
            # Delete participations first (foreign key)
            cursor.execute("DELETE FROM participations WHERE drive_id = ?", (drive_id,))
            # Delete drive
            cursor.execute("DELETE FROM drives WHERE id = ?", (drive_id,))
            print(f"Deleted: {title} (ID: {drive_id})")
        
        conn.commit()
    except sqlite3.OperationalError as e:
        print(f"Database Error: {e}")
    finally:
        conn.close()
    
    print("Cleanup complete.")

if __name__ == "__main__":
    cleanup_failed_drives()
