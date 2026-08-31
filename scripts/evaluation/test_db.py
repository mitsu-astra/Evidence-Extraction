import os

from dotenv import load_dotenv
from supabase import create_client

# Try both locations
load_dotenv("c:/Projects/RTRP/Evidence-Extraction/.env")

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_KEY")

print(f"URL: {url}")
print(f"Key ends with: {key[-5:] if key else 'None'}")

if not url or not key or "your_supabase" in url:
    print("[FAILURE] Config not found or contains placeholders.")
else:
    try:
        supabase = create_client(url, key)
        print("[SUCCESS] Connection object created.")
        # Try a simple query
        try:
            supabase.table("forensic_users").select("count").execute()
            print("[SUCCESS] Database connection successful and table exists.")
        except Exception as e:
            print(f"[FAILURE] Table check failed: {e}")
    except Exception as e:
        print(f"[FAILURE] Connection failed: {e}")
