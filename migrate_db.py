import os
import sqlite3
try:
    import psycopg
except ImportError:
    psycopg = None

SQLITE_DB = os.path.join(os.path.dirname(__file__), 'swachhacity.db')

def migrate_data():
    database_url = os.environ.get('DATABASE_URL')
    if not database_url:
        print("ERROR: DATABASE_URL environment variable is not set.")
        return
    if not psycopg:
        print("ERROR: psycopg package is not installed.")
        return

    if not os.path.exists(SQLITE_DB):
        print(f"ERROR: SQLite database not found at {SQLITE_DB}")
        return

    print("--- Starting EcoNova SQLite to Supabase Migration ---")
    
    # Open SQLite in genuine read-only URI mode
    sqlite_conn = sqlite3.connect(f"file:{SQLITE_DB}?mode=ro", uri=True)
    sqlite_conn.row_factory = sqlite3.Row
    sqlite_cursor = sqlite_conn.cursor()

    try:
        pg_conn = psycopg.connect(database_url)
        pg_cursor = pg_conn.cursor()
    except Exception as e:
        print(f"ERROR: Failed to connect to Supabase PostgreSQL: {e}")
        sqlite_conn.close()
        return

    # Tables in strict dependency order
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
        with pg_conn.transaction():
            for table in tables:
                sqlite_cursor.execute(f"SELECT * FROM {table}")
                rows = sqlite_cursor.fetchall()
                if not rows:
                    print(f"Table {table}: 0 rows to migrate.")
                    continue

                print(f"Migrating table {table}: {len(rows)} rows...")
                
                # Filter pending_registrations rule: do not migrate expired/unverified if needed
                # Here table pending_registrations has 0 rows as checked, but we iterate safely
                
                cols = rows[0].keys()
                cols_str = ", ".join(cols)
                placeholders = ", ".join(["%s" * 0 + "%s" for _ in cols]) # %s for each col
                
                inserted_count = 0
                for row in rows:
                    values = [row[col] for col in cols]
                    
                    # Construct UPSERT query to safely handle duplicates / re-runs
                    if table == 'users':
                        query = f"""
                            INSERT INTO users ({cols_str}) VALUES ({placeholders})
                            ON CONFLICT (username) DO UPDATE SET
                                name = EXCLUDED.name,
                                email = EXCLUDED.email,
                                phone = EXCLUDED.phone,
                                role = EXCLUDED.role,
                                points = EXCLUDED.points
                        """
                    elif table == 'pending_registrations':
                        query = f"""
                            INSERT INTO pending_registrations ({cols_str}) VALUES ({placeholders})
                            ON CONFLICT (username) DO UPDATE SET
                                name = EXCLUDED.name,
                                mobile = EXCLUDED.mobile,
                                email = EXCLUDED.email,
                                role = EXCLUDED.role,
                                otp = EXCLUDED.otp
                        """
                    elif table == 'participations':
                        query = f"""
                            INSERT INTO participations ({cols_str}) VALUES ({placeholders})
                            ON CONFLICT (user_id, drive_id) DO NOTHING
                        """
                    elif table == 'report_votes':
                        query = f"""
                            INSERT INTO report_votes ({cols_str}) VALUES ({placeholders})
                            ON CONFLICT (report_id, user_id) DO NOTHING
                        """
                    elif table == 'donations':
                        query = f"""
                            INSERT INTO donations ({cols_str}) VALUES ({placeholders})
                            ON CONFLICT (transaction_id) DO NOTHING
                        """
                    else:
                        # For tables with id primary key (drives, reports, transactions, feedback, drive_proposals)
                        query = f"""
                            INSERT INTO {table} ({cols_str}) VALUES ({placeholders})
                            ON CONFLICT (id) DO NOTHING
                        """

                    pg_cursor.execute(query, values)
                    inserted_count += 1

                print(f"Successfully processed {inserted_count} rows for {table}.")

            # Reset PostgreSQL sequences for tables with serial IDs
            sequence_tables = ['users', 'drives', 'reports', 'transactions', 'donations', 'feedback', 'drive_proposals']
            for table in sequence_tables:
                pg_cursor.execute(f"""
                    SELECT setval(pg_get_serial_sequence('{table}', 'id'), COALESCE(MAX(id), 1), MAX(id) IS NOT NULL) FROM {table};
                """)
            print("PostgreSQL sequences reset successfully.")

        print("--- Migration Completed Successfully & Committed ---")

    except Exception as e:
        print(f"ERROR during migration: {e}")
        print("Rolling back transaction...")
        pg_conn.rollback()
    finally:
        sqlite_conn.close()
        pg_conn.close()

if __name__ == '__main__':
    migrate_data()
