import os
try:
    import psycopg
    import psycopg.rows
except ImportError:
    psycopg = None

def alter_drives_schema():
    database_url = os.environ.get('DATABASE_URL')
    if not database_url:
        print("ERROR: DATABASE_URL environment variable is not set.")
        return

    if not psycopg:
        print("ERROR: psycopg package is not installed.")
        return

    print("--- Connecting to Supabase PostgreSQL to Update public.drives Schema ---")

    try:
        with psycopg.connect(database_url, row_factory=psycopg.rows.dict_row) as conn:
            with conn.cursor() as cur:
                # 1. Check row count before
                cur.execute("SELECT COUNT(*) AS cnt FROM public.drives;")
                before_row = cur.fetchone()
                before_count = before_row['cnt'] if before_row else 0
                print(f"Drives row count BEFORE: {before_count}")

                # 2. Inspect existing columns in public.drives
                cur.execute("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_schema = 'public' AND table_name = 'drives';
                """)
                existing_cols = [row['column_name'] for row in cur.fetchall()]
                print(f"Existing columns in public.drives: {existing_cols}")

                added = []
                already_existed = []

                # 3. Add columns inside a transaction block
                with conn.transaction():
                    for col in ['proof_image', 'failure_reason']:
                        if col in existing_cols:
                            already_existed.append(col)
                            print(f"Column '{col}' already exists.")
                        else:
                            print(f"Adding nullable TEXT column '{col}'...")
                            cur.execute(f"ALTER TABLE public.drives ADD COLUMN IF NOT EXISTS {col} TEXT;")
                            added.append(col)

                # 4. Verify columns exist with TEXT data type and nullable status
                cur.execute("""
                    SELECT column_name, data_type, is_nullable 
                    FROM information_schema.columns 
                    WHERE table_schema = 'public' AND table_name = 'drives' 
                      AND column_name IN ('proof_image', 'failure_reason');
                """)
                verifications = cur.fetchall()
                print("Verification of added/existing columns:")
                for v in verifications:
                    print(f"  - {v['column_name']}: type={v['data_type']}, nullable={v['is_nullable']}")

                # 5. Check row count after
                cur.execute("SELECT COUNT(*) AS cnt FROM public.drives;")
                after_row = cur.fetchone()
                after_count = after_row['cnt'] if after_row else 0
                print(f"Drives row count AFTER: {after_count}")

                if before_count == after_count:
                    print("SUCCESS: Transaction committed successfully and row count remained unchanged.")
                else:
                    print("WARNING: Row count changed during schema alteration!")

                print(f"Summary -> Added: {added}, Already Existed: {already_existed}")

    except Exception as e:
        print(f"ERROR during Supabase schema update: {e}")

if __name__ == '__main__':
    alter_drives_schema()
