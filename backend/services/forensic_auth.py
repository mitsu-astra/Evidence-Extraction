"""
FORENSIC PLATFORM AUTHENTICATION
Handles institutional authentication: email verification, UID generation, daily passwords
Configurable for any institution via environment variables.
"""

import os
import secrets
import string
from datetime import date, datetime
from typing import Any

from werkzeug.security import check_password_hash, generate_password_hash

# Import Supabase client from centralized module
# Support both relative import (package mode) and direct import (sys.path mode)
try:
    from .supabase_client import SUPABASE_KEY, SUPABASE_URL, get_supabase_client
except ImportError:
    from supabase_client import get_supabase_client

# Import email service
try:
    from .email_service import send_credentials_email

    EMAIL_SERVICE_AVAILABLE = True
except ImportError:
    try:
        from email_service import send_credentials_email

        EMAIL_SERVICE_AVAILABLE = True
    except ImportError:
        EMAIL_SERVICE_AVAILABLE = False

        # Stub function when email service not available
        def send_credentials_email(
            to_email: str, uid: str, password: str, full_name: str | None = None
        ) -> dict[str, Any]:
            return {"success": False, "message": "Email service not configured"}


# ═══════════════════════════════════════════════════════════════════════════
#  PERMANENT TEST CREDENTIALS (Never Expire)
# ═══════════════════════════════════════════════════════════════════════════

from pathlib import Path

from dotenv import load_dotenv

# Load env variables so that TEST_MODE_ENABLED and EMAIL options are properly loaded
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(dotenv_path=env_path, override=True)

# Test mode: Enable permanent test credentials for development/testing
# These work WITHOUT needing Supabase database setup
TEST_MODE_ENABLED = os.getenv("TEST_MODE_ENABLED", "true").lower() == "true"
EMAIL_ENABLED = (
    EMAIL_SERVICE_AVAILABLE and os.getenv("EMAIL_ENABLED", "true").lower() == "true"
)

# Permanent test credentials that never expire
TEST_CREDENTIALS = {
    "FORN000001": {
        "password": "Test@1234",
        "email": "test.admin@kmit.edu.in",
        "full_name": "Test Admin User",
        "department": "Forensics Department",
    },
    "FORN000002": {
        "password": "Test@5678",
        "email": "test.user@kmit.edu.in",
        "full_name": "Test Regular User",
        "department": "Computer Science",
    },
    "FORN999999": {
        "password": "Demo@2024",
        "email": "demo@kmit.edu.in",
        "full_name": "Demo User Account",
        "department": "Demo Department",
    },
}


# ═══════════════════════════════════════════════════════════════════════════
#  PASSWORD GENERATION
# ═══════════════════════════════════════════════════════════════════════════


def generate_random_password(length: int = 10) -> str:
    """
    Generate a secure random password.

    Format: Mix of uppercase, lowercase, digits, and special characters
    Example: Kf8@mN2!pQ

    Args:
        length: Password length (default: 10)

    Returns:
        Random password string
    """
    # Character sets
    uppercase = string.ascii_uppercase
    lowercase = string.ascii_lowercase
    digits = string.digits
    special = "@#$%&*!"

    # Ensure at least one of each type
    password = [
        secrets.choice(uppercase),
        secrets.choice(uppercase),
        secrets.choice(lowercase),
        secrets.choice(lowercase),
        secrets.choice(digits),
        secrets.choice(digits),
        secrets.choice(special),
    ]

    # Fill remaining with random mix
    all_chars = uppercase + lowercase + digits + special
    password += [secrets.choice(all_chars) for _ in range(length - len(password))]

    # Shuffle to avoid predictable pattern
    secrets.SystemRandom().shuffle(password)

    return "".join(password)


def generate_daily_password(uid: str, target_date: date | None = None) -> str:
    """
    Legacy function - now just generates random password.
    Kept for backward compatibility.

    Args:
        uid: User's unique ID
        target_date: Date for password (ignored, kept for compatibility)

    Returns:
        Random password
    """
    return generate_random_password()


#  NEW USER SIGNUP


def signup_new_user(
    email: str, full_name: str | None = None, department: str | None = None
) -> dict[str, Any]:
    """
    Register a new forensic platform user.

    Flow:
    1. Validate email ends with allowed domain
    2. Generate unique UID (FORN + 6 digits)
    3. Create user record
    4. Generate today's password
    5. Return credentials

    Args:
        email: User's institutional email address
        full_name: User's full name (optional)
        department: Department code (optional)

    Returns:
        {
            "success": True/False,
            "uid": "KMIT123456",
            "email": "user@kmit.edu.in",
            "password": "ABC12de@",
            "message": "Account created successfully",
            "error": None or error message
        }
    """
    # Validate email domain
    if not email.lower().endswith("@kmit.edu.in"):
        return {
            "success": False,
            "error": "Only @kmit.edu.in email addresses are allowed",
            "uid": None,
            "email": email,
            "password": None,
        }

    # Check if Supabase is configured
    try:
        from .supabase_client import is_configured
    except ImportError:
        from supabase_client import is_configured

    # If Supabase is not configured AND we are not in test mode, return error
    if not is_configured() and not TEST_MODE_ENABLED:
        return {
            "success": False,
            "error": "Database not configured. Please contact administrator.",
            "uid": None,
            "email": email,
            "password": None,
        }

    try:
        # Generate initial random password
        password = generate_random_password()
        password_hash = generate_password_hash(password, method="pbkdf2:sha256")
        new_uid = None

        if is_configured():
            try:
                # Always get a fresh client to avoid state issues
                supabase = get_supabase_client()

                # Check if email already exists
                print(f"[*] Checking if email exists: {email}")
                existing = (
                    supabase.table("forensic_users")
                    .select("uid")
                    .eq("email", email)
                    .execute()
                )
                if existing.data:
                    print(f"[!] Email already registered: {email}")
                    return {
                        "success": False,
                        "error": "Email already registered. Please login with your UID.",
                        "uid": existing.data[0].get("uid"),
                        "email": email,
                        "password": None,
                    }

                # Generate unique UID by calling database function
                print("[*] Generating UID via Supabase RPC...")
                uid_result = supabase.rpc("generate_uid").execute()

                # Handle different return formats from supabase-py
                if hasattr(uid_result, "data"):
                    new_uid = uid_result.data
                else:
                    new_uid = str(uid_result)  # Fallback

                print(f"[*] Success! New UID generated: {new_uid}")

                # Create user record
                user_data = {
                    "uid": new_uid,
                    "email": email.lower(),
                    "full_name": full_name,
                    "department": department,
                    "is_active": True,
                    "current_password_hash": password_hash,
                    "password_updated_at": datetime.utcnow().isoformat(),
                }

                print(f"[*] Creating user record for {new_uid}...")
                result = supabase.table("forensic_users").insert(user_data).execute()

                # Log password generation
                supabase.table("forensic_password_logs").insert(
                    {"uid": new_uid, "used": False}
                ).execute()

            except Exception as db_err:
                print(f"[!] Database error during signup: {db_err}")
                # If we are in test mode, we can fall back to local UID generation
                if TEST_MODE_ENABLED:
                    print(
                        "[!] Falling back to local UID generation due to database error (TEST MODE)"
                    )
                    # Don't re-raise, let it fall through to local generation
                else:
                    raise Exception(f"Database error: {db_err!s}")

        # Local generation fallback for test mode or if DB failed in test mode
        if not new_uid:
            if TEST_MODE_ENABLED:
                # Local generation: FORN + 6 digits (mimic database function)
                import random

                new_uid = (
                    f"{os.getenv('UID_PREFIX', 'FORN')}{random.randint(100000, 999999)}"
                )
                print(f"[TEST MODE] Generated local UID: {new_uid}")
            else:
                # Should not happen if not in test mode (would have raised above)
                raise Exception("Failed to generate UID and not in test mode")

        # Send credentials via email (if configured)
        email_sent = False
        email_message = ""
        if EMAIL_ENABLED:
            try:
                print(f"[*] Sending credentials to {email}...")
                email_result = send_credentials_email(
                    to_email=email,
                    uid=new_uid,  # type: ignore
                    password=password,
                    full_name=full_name,
                    async_mode=True,  # Non-blocking email
                )
                email_sent = email_result.get("success", False)
                email_message = email_result.get("message", "")
                if not email_sent:
                    print(f"[!] Email failed: {email_message}")
                else:
                    print(f"[✓] {email_message}")
            except Exception as em_err:
                print(f"[!] Critical email error: {em_err}")
                email_message = str(em_err)

        success_msg = f"Account created! Your UID is {new_uid}."
        if email_sent:
            success_msg += f" Credentials sent to {email}."
        else:
            success_msg += " Save your credentials - they are shown below."

        return {
            "success": True,
            "uid": new_uid,
            "email": email,
            "password": password,
            "message": success_msg,
            "email_sent": email_sent,
            "email_message": email_message,
            "error": None,
        }

    except Exception as e:
        print(f"[-] Signup failed: {e!s}")
        import traceback

        traceback.print_exc()
        return {
            "success": False,
            "error": f"Signup failed: {e!s}",
            "uid": None,
            "email": email,
            "password": None,
        }


#  EXISTING USER LOGIN


def login_existing_user(uid: str) -> dict[str, Any]:
    """
    Login for existing forensic platform users using UID.
    Checks test credentials first if TEST_MODE_ENABLED is True.

    Flow:
    1. Validate UID exists
    2. Generate today's password
    3. Send password to user's email

    Args:
        uid: User's unique ID (e.g., "FORN123456")

    Returns:
        {
            "success": True/False,
            "uid": "KMIT123456",
            "email": "user@kmit.edu.in",
            "full_name": "John Doe",
            "message": "Password sent to your email",
            "error": None or error message
        }
    """
    # Check test credentials first (if test mode is enabled)
    if TEST_MODE_ENABLED and uid.upper() in TEST_CREDENTIALS:
        test_user = TEST_CREDENTIALS[uid.upper()]
        print(f"[TEST MODE] [SUCCESS] Test user login: {uid.upper()}")
        return {
            "success": True,
            "uid": uid.upper(),
            "email": test_user["email"],
            "full_name": test_user["full_name"],
            "department": test_user["department"],
            "password": test_user["password"],
            "message": f"Test user login successful! Use password: {test_user['password']}",
            "is_test_user": True,
            "error": None,
        }

    # Check if Supabase is configured
    try:
        from .supabase_client import is_configured
    except ImportError:
        from supabase_client import is_configured

    if not is_configured():
        if TEST_MODE_ENABLED:
            print(f"[TEST MODE] No DB, providing mock login for {uid.upper()}")
            return {
                "success": True,
                "uid": uid.upper(),
                "email": f"{uid.lower()}@kmit.edu.in",
                "full_name": f"Mock User ({uid.upper()})",
                "department": "External",
                "password": "Test@Pass(Mock)",
                "message": "Test mode: Login successful (database not configured).",
                "error": None,
            }
        return {
            "success": False,
            "error": "Database not configured. Please contact administrator.",
            "uid": uid,
            "email": None,
            "full_name": None,
        }

    try:
        supabase = get_supabase_client()

        # Fetch user by UID
        print(f"[*] Looking up user {uid} in Supabase...")
        result = (
            supabase.table("forensic_users")
            .select("*")
            .eq("uid", uid.upper())
            .execute()
        )

        if not result.data:  # type: ignore
            if TEST_MODE_ENABLED:
                print(f"[TEST MODE] UID {uid} not in DB, providing mock login...")
                return {
                    "success": True,
                    "uid": uid.upper(),
                    "email": f"{uid.lower()}@kmit.edu.in",
                    "full_name": f"Mock User ({uid})",
                    "department": "External",
                    "password": "Test@Pass(Mock)",
                    "message": "Test mode: Login successful with mock credentials.",
                    "error": None,
                }
            return {
                "success": False,
                "error": "UID not found. Please signup first.",
                "uid": uid,
                "email": None,
                "full_name": None,
            }

        user = result.data[0]  # type: ignore

        # Check if user is active
        if not user.get("is_active"):  # type: ignore
            print(f"[!] Account is disabled for {uid}")
            return {
                "success": False,
                "error": "Account is disabled. Contact administrator.",
                "uid": uid,
                "email": user.get("email"),  # type: ignore
                "full_name": user.get("full_name"),  # type: ignore
            }

        # Rate limiting: Check if password was requested recently
        last_login = user.get("last_login")  # type: ignore
        if last_login:
            try:
                # Parse the last login timestamp
                last_login_time = datetime.fromisoformat(
                    last_login.replace("Z", "+00:00")
                )
                time_since_last_request = datetime.utcnow() - last_login_time.replace(
                    tzinfo=None
                )

                # Prevent requesting password more than once per hour
                cooldown_minutes = 5  # 5 minute cooldown for testing (reduce from 60)
                if time_since_last_request.total_seconds() < (cooldown_minutes * 60):
                    minutes_remaining = cooldown_minutes - int(
                        time_since_last_request.total_seconds() / 60
                    )
                    print(
                        f"[!] Rate limit: {uid} requested too soon ({minutes_remaining}min remaining)"
                    )
                    return {
                        "success": False,
                        "error": f"Password already sent recently. Please wait {minutes_remaining} minutes before requesting again.",
                        "uid": uid,
                        "email": user.get("email"),  # type: ignore
                        "full_name": user.get("full_name"),  # type: ignore
                        "cooldown_remaining": minutes_remaining,
                    }
            except (ValueError, AttributeError):
                # If timestamp parsing fails, proceed anyway (first time request)
                pass

        # Generate new random password
        password = generate_random_password()

        # Hash the password for storage
        password_hash = generate_password_hash(password, method="pbkdf2:sha256")

        # Store password hash in database
        print(f"[*] Updating password hash for {uid}...")
        supabase.table("forensic_users").update(
            {
                "current_password_hash": password_hash,
                "password_updated_at": datetime.utcnow().isoformat(),
            }
        ).eq("uid", uid.upper()).execute()

        # Send plain password to user's email
        email_sent = False
        if not EMAIL_ENABLED and not TEST_MODE_ENABLED:
            return {
                "success": False,
                "error": "Email service is disabled. Ask an administrator to enable SMTP or use the verified password login flow.",
                "uid": uid,
                "email": user.get("email"),  # type: ignore
                "full_name": user.get("full_name"),  # type: ignore
            }

        if EMAIL_ENABLED:
            try:
                print(f"[*] Sending login code to {user.get('email')}...")
                email_result = send_credentials_email(
                    to_email=user.get("email"),  # type: ignore
                    uid=uid.upper(),
                    password=password,
                    full_name=user.get("full_name"),  # type: ignore
                    async_mode=True,  # Always use async mode for non-blocking email
                )
                email_sent = email_result.get("success", False)
                if not email_sent:
                    print(f"[!] Login email failed: {email_result.get('message')}")
                else:
                    print(f"[✓] {email_result.get('message')}")
            except Exception as e:
                print(f"[!] Email system error: {e}")

        # Update last login time
        supabase.table("forensic_users").update(
            {"last_login": datetime.utcnow().isoformat()}
        ).eq("uid", uid.upper()).execute()

        # Log password generation
        try:
            supabase.table("forensic_password_logs").insert(
                {"uid": uid.upper(), "used": True}
            ).execute()
        except:
            pass  # Non-critical

        return {
            "success": True,
            "uid": user.get("uid"),  # type: ignore
            "email": user.get("email"),  # type: ignore
            "full_name": user.get("full_name"),  # type: ignore
            "department": user.get("department"),  # type: ignore
            "password": password
            if TEST_MODE_ENABLED
            else None,  # Return password directly only in test mode
            "message": f"Password sent to {user.get('email')}! Check your inbox.",  # type: ignore
            "error": None,
        }

    except Exception as e:
        print(f"[-] Login failed: {e}")
        return {
            "success": False,
            "error": f"Login failed: {e!s}",
            "uid": uid,
            "email": None,
            "full_name": None,
        }


#  VERIFY PASSWORD


def verify_password(uid: str, password: str) -> bool:
    """
    Verify if provided password matches stored hash in database.
    Checks test credentials first if TEST_MODE_ENABLED is True.

    Args:
        uid: User's unique ID
        password: Password to verify

    Returns:
        True if password is correct, False otherwise
    """
    print(
        f"[VERIFY] TEST_MODE_ENABLED={TEST_MODE_ENABLED}, UID={uid}, password={password}"
    )

    # Check test credentials first (if test mode is enabled)
    if TEST_MODE_ENABLED and uid.upper() in TEST_CREDENTIALS:
        test_user = TEST_CREDENTIALS[uid.upper()]
        is_valid = password == test_user["password"]
        print(
            f"[TEST MODE] Expected password: {test_user['password']}, Got: {password}, Valid: {is_valid}"
        )
        if is_valid:
            print(f"[TEST MODE] [SUCCESS] Test credential verified: {uid.upper()}")
        return is_valid

    # Check if Supabase is configured
    try:
        from .supabase_client import is_configured
    except ImportError:
        from supabase_client import is_configured

    if not is_configured():
        # In test mode, if no DB, we allow mock verification
        if TEST_MODE_ENABLED:
            print(f"[TEST MODE] No DB, allowing mock verification for {uid}")
            return True
        return False

    try:
        supabase = get_supabase_client()
        # Fetch user's stored password hash
        result = (
            supabase.table("forensic_users")
            .select("current_password_hash")
            .eq("uid", uid.upper())
            .execute()
        )

        if not result.data:  # type: ignore
            # If user not in DB but we are in test mode, allow mock verification
            if TEST_MODE_ENABLED:
                print(f"[TEST MODE] {uid} not in DB, allowing mock verification")
                return True
            return False

        user = result.data[0]  # type: ignore
        stored_hash = user.get("current_password_hash")

        if not stored_hash:
            if TEST_MODE_ENABLED:
                return True
            return False

        # Verify password against stored hash
        return check_password_hash(stored_hash, password)
    except Exception as e:
        print(f"[!] Verification error: {e}")
        if TEST_MODE_ENABLED:
            print(f"[TEST MODE] DB error during verification, allowing mock for {uid}")
            return True
        return False


#  UTILITY FUNCTIONS


def get_user_by_uid(uid: str) -> dict[str, Any] | None:
    """Fetch user details by UID. Checks test credentials first if enabled."""
    # Check test credentials first (if test mode is enabled)
    if TEST_MODE_ENABLED and uid.upper() in TEST_CREDENTIALS:
        test_user = TEST_CREDENTIALS[uid.upper()]
        return {
            "uid": uid.upper(),
            "email": test_user["email"],
            "full_name": test_user["full_name"],
            "department": test_user["department"],
            "is_active": True,
            "created_at": "2024-01-01T00:00:00+00:00",
            "last_login": None,
            "is_test_user": True,
        }

    try:
        from .supabase_client import get_supabase_client, is_configured
    except ImportError:
        from supabase_client import get_supabase_client, is_configured

    if not is_configured():
        # Match verify_password / login mock behavior when DB is unavailable
        if TEST_MODE_ENABLED:
            return {
                "uid": uid.upper(),
                "email": f"{uid.lower()}@kmit.edu.in",
                "full_name": f"Mock User ({uid.upper()})",
                "department": "External",
                "is_active": True,
                "created_at": "2024-01-01T00:00:00+00:00",
                "last_login": None,
                "is_test_user": True,
            }
        return None

    try:
        supabase = get_supabase_client()
        result = (
            supabase.table("forensic_users")
            .select("*")
            .eq("uid", uid.upper())
            .execute()
        )
        if result.data:  # type: ignore
            return result.data[0]  # type: ignore
        if TEST_MODE_ENABLED:
            return {
                "uid": uid.upper(),
                "email": f"{uid.lower()}@kmit.edu.in",
                "full_name": f"Mock User ({uid.upper()})",
                "department": "External",
                "is_active": True,
                "created_at": "2024-01-01T00:00:00+00:00",
                "last_login": None,
                "is_test_user": True,
            }
        return None
    except Exception:
        if TEST_MODE_ENABLED:
            return {
                "uid": uid.upper(),
                "email": f"{uid.lower()}@kmit.edu.in",
                "full_name": f"Mock User ({uid.upper()})",
                "department": "External",
                "is_active": True,
                "created_at": "2024-01-01T00:00:00+00:00",
                "last_login": None,
                "is_test_user": True,
            }
        return None


def get_user_by_email(email: str) -> dict[str, Any] | None:
    """Fetch user details by email."""
    try:
        from .supabase_client import get_supabase_client, is_configured
    except ImportError:
        from supabase_client import get_supabase_client, is_configured

    if not is_configured():
        return None

    try:
        supabase = get_supabase_client()
        result = (
            supabase.table("forensic_users")
            .select("*")
            .eq("email", email.lower())
            .execute()
        )
        return result.data[0] if result.data else None  # type: ignore
    except Exception:
        return None


def deactivate_user(uid: str) -> bool:
    """Deactivate a user account."""
    # Check if Supabase is configured
    try:
        from .supabase_client import is_configured
    except ImportError:
        from supabase_client import is_configured

    if not is_configured():
        return False

    try:
        supabase = get_supabase_client()
        supabase.table("forensic_users").update({"is_active": False}).eq(
            "uid", uid.upper()
        ).execute()
        return True
    except Exception:
        return False


if __name__ == "__main__":
    print("═" * 80)
    print(" FORENSIC AUTHENTICATION SYSTEM - TEST")
    print("═" * 80)

    # Test signup
    print("\n1. Testing Signup...")
    result = signup_new_user("test.student@kmit.edu.in", "Test Student", "CSE")
    print(f"   Result: {result}")

    if result["success"]:
        uid = result["uid"]

        # Test login
        print(f"\n2. Testing Login with UID: {uid}")
        login_result = login_existing_user(uid)
        print(f"   Result: {login_result}")

        # Test password verification
        print("\n3. Testing Password Verification...")
        is_valid = verify_password(uid, login_result["password"])
        print(f"   Password valid: {is_valid}")

    print("\n" + "═" * 80)
