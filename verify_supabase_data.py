import os
try:
    import psycopg
    import psycopg.rows
except ImportError:
    psycopg = None

def verify_supabase_data():
    database_url = os.environ.get('DATABASE_URL')
    if not database_url:
        print("ERROR: DATABASE_URL environment variable is not set.")
        return

    if not psycopg:
        print("ERROR: psycopg package is not installed.")
        return

    print("--- Verifying Supabase PostgreSQL Data (Read-Only) ---")

    tables = [
        'users',
        'drives',
        'participations',
        'pending_registrations',
        'reports',
        'transactions',
        'donations',
        'feedback',
        'report_votes',
        'drive_proposals'
    ]

    try:
        # Connect and set read-only transaction
        with psycopg.connect(database_url, row_factory=psycopg.rows.dict_row) as conn:
            with conn.cursor() as cur:
                # Enforce read-only transaction explicitly
                cur.execute("SET TRANSACTION READ ONLY;")

                print("\n1. Table Row Counts:")
                for table in tables:
                    try:
                        cur.execute(f"SELECT COUNT(*) AS count FROM {table};")
                        row = cur.fetchone()
                        count = row['count'] if row else 0
                        print(f"   - {table}: {count} rows")
                    except Exception as e:
                        print(f"   - {table}: Error querying ({e})")

                print("\n2. Duplicate Username Check (users table):")
                try:
                    cur.execute("""
                        SELECT username, COUNT(*) as cnt 
                        FROM users 
                        GROUP BY username 
                        HAVING COUNT(*) > 1;
                    """)
                    duplicates = cur.fetchall()
                    if duplicates:
                        print("   WARNING: Duplicate usernames found!")
                        for d in duplicates:
                            print(f"     * {d['username']}: {d['cnt']} occurrences")
                    else:
                        print("   OK: No duplicate usernames found.")
                except Exception as e:
                    print(f"   - Could not check duplicates: {e}")

        print("\n--- Verification Completed Safely ---")

    except Exception as e:
        print(f"ERROR: Failed to connect or query Supabase PostgreSQL: {e}")

if __name__ == '__main__':
    verify_supabase_data()
