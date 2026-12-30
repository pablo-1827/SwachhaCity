
import os
from urllib.parse import urlsplit
import psycopg

database_url = os.environ.get("DATABASE_URL")

if not database_url:
    print("ERROR: DATABASE_URL is missing.")
    raise SystemExit(1)

u = urlsplit(database_url)

print("Connection string validation:")
print("Scheme:", u.scheme)
print("Host present:", bool(u.hostname))
print("Username present:", bool(u.username))
print("Password present:", bool(u.password))
print("Database:", u.path)

if u.scheme not in ("postgresql", "postgres"):
    print("ERROR: Invalid PostgreSQL URI.")
    raise SystemExit(1)

if not all([u.hostname, u.username, u.password, u.path]):
    print("ERROR: Connection string is incomplete.")
    raise SystemExit(1)

try:
    with psycopg.connect(database_url, connect_timeout=15) as conn:
        database = conn.execute(
            "SELECT current_database()"
        ).fetchone()[0]

        print("\nSUPABASE CONNECTION SUCCESSFUL")
        print("Database:", database)

except Exception as e:
    print("\nCONNECTION FAILED")
    print(type(e).__name__ + ":", str(e))
