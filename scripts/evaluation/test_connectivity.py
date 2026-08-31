import os
import smtplib
import socket
import sys
from pathlib import Path

from dotenv import load_dotenv

# Add project root to sys.path
root_path = Path(__file__).parent.parent
if str(root_path) not in sys.path:
    sys.path.insert(0, str(root_path))


def test_dns(hostname):
    print(f"[*] Testing DNS resolution for {hostname}...")
    try:
        addr = socket.gethostbyname(hostname)
        print(f"    [SUCCESS] Resolved to: {addr}")
        return True
    except socket.gaierror as e:
        print(f"    [FAILURE] DNS Resolution failed: {e}")
        return False


def test_supabase_client():
    print("\n[*] Testing Supabase connection...")
    try:
        from backend.services.supabase_client import get_supabase_client, is_configured

        if not is_configured():
            print("    [FAILURE] Supabase not configured in .env")
            return

        client = get_supabase_client()
        # Simple query
        result = (
            client.table("forensic_users")
            .select("count", count="exact")
            .limit(1)
            .execute()
        )
        print(
            f"    [SUCCESS] Supabase connected successfully! User count: {result.count}"
        )
    except Exception as e:
        print(f"    [FAILURE] Supabase error: {e}")


def test_gmail_smtp():
    print("\n[*] Testing Gmail SMTP connection...")
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    sender_email = os.getenv("SENDER_EMAIL", "")
    sender_password = os.getenv("SENDER_PASSWORD", "")

    if not sender_email or not sender_password:
        print("    [FAILURE] Gmail credentials not found in .env")
        return

    try:
        print(f"    [*] Connecting to {smtp_server}:{smtp_port}...")
        with smtplib.SMTP(smtp_server, smtp_port, timeout=10) as server:
            server.starttls()
            print(f"    [*] Logging in as {sender_email}...")
            server.login(sender_email, sender_password)
            print("    [SUCCESS] SMTP Login successful!")
    except Exception as e:
        print(f"    [FAILURE] SMTP error: {e}")


if __name__ == "__main__":
    # Load .env
    env_path = Path(__file__).parent.parent / ".env"
    load_dotenv(dotenv_path=env_path)

    print("=" * 50)
    print("      CONNECTIVITY DIAGNOSTIC TOOL")
    print("=" * 50)

    # Check key hosts
    supabase_url = os.getenv("SUPABASE_URL", "")
    if supabase_url:
        import urllib.parse

        hostname = urllib.parse.urlparse(supabase_url).hostname
        test_dns(hostname)

    test_dns("smtp.gmail.com")
    test_dns("api.groq.com")

    # Test actual connections
    test_supabase_client()
    test_gmail_smtp()

    print("\n" + "=" * 50)
    print("  If DNS fails, check your internet connection.")
    print("  If Supabase fails but DNS works, check your keys.")
    print("  If SMTP fails but DNS works, check your App Password.")
    print("=" * 50)
