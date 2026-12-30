
from urllib.parse import quote

password = input("Enter your Supabase database password: ")

encoded = quote(password, safe="")

print("\nURL-encoded password:")
print(encoded)
