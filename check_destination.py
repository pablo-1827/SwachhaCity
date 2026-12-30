
import os
import psycopg

tables = [
    "users",
    "drives",
    "participations",
    "pending_registrations",
    "reports",
    "transactions",
    "donations",
    "feedback",
    "report_votes",
    "drive_proposals",
]

database_url = os.environ.get("DATABASE_URL")

if not database_url:
    print("ERROR: DATABASE_URL is missing.")
    raise SystemExit(1)

try:
    with psycopg.connect(database_url, connect_timeout=15) as conn:

        # Ensure this transaction cannot modify database data.
        conn.execute("SET TRANSACTION READ ONLY")

        print("\nECONOVA SUPABASE DESTINATION AUDIT")
        print("-----------------------------------")

        existing_tables = {
            row[0]
            for row in conn.execute("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
            """).fetchall()
        }

        total = 0

        for table in tables:
            if table not in existing_tables:
                print(f"{table}: TABLE MISSING")
                continue

            count = conn.execute(
                f'SELECT COUNT(*) FROM public."{table}"'
            ).fetchone()[0]

            print(f"{table}: {count} records")
            total += count

        print("-----------------------------------")
        print("TOTAL RECORDS:", total)
        print("READ-ONLY AUDIT COMPLETED")

except Exception as e:
    print("\nAUDIT FAILED")
    print(type(e).__name__ + ":", str(e))
