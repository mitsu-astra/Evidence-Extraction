"""
FORENSIC PLATFORM AUTHENTICATION
Handles institutional authentication: email verification, UID generation, daily passwords
Configurable for any institution via environment variables.
"""

import os
import hashlib
import secrets
import string
from datetime import datetime, date
from typing import Dict, Any, Optional, Tuple
from werkzeug.security import generate_password_hash, check_password_hash

# Import Supabase client from centralized module
# Support both relative import (package mode) and direct import (sys.path mode)
try:
    from .supabase_client import get_supabase_client, SUPABASE_URL, SUPABASE_KEY
except ImportError:
    from supabase_client import get_supabase_client, SUPABASE_URL, SUPABASE_KEY

# Import email service
try:
    from .email_service import send_credentials_email
    EMAIL_ENABLED = True
except ImportError:
    try:
        from email_service import send_credentials_email
        EMAIL_ENABLED = True
    except ImportError:
        EMAIL_ENABLED = False
        # Stub function when email service not available
        def send_credentials_email(to_email: str, uid: str, password: str, full_name: Optional[str] = None) -> Dict[str, Any]:
            return {"success": False, "message": "Email service not configured"}


# ═══════════════════════════════════════════════════════════════════════════
#  PERMANENT TEST CREDENTIALS (Never Expire)
# ═══════════════════════════════════════════════════════════════════════════

# Test mode: Enable permanent test credentials for development/testing
# These work WITHOUT needing Supabase database setup
TEST_MODE_ENABLED = os.getenv("TEST_MODE_ENABLED", "true").lower() == "true"

# Permanent test credentials that never expire
TEST_CREDENTIALS = {
    "FORN000001": {
        "password": "Test@1234",
        "email": "test.admin@kmit.edu.in",
        "full_name": "Test Admin User",
        "department": "Forensics Department"
    },
    "FORN000002": {
        "password": "Test@5678",
        "email": "test.user@kmit.edu.in",
        "full_name": "Test Regular User",
        "department": "Computer Science"
    },
    "FORN999999": {
        "password": "Demo@2024",
        "email": "demo@kmit.edu.in",
        "full_name": "Demo User Account",
        "department": "Demo Department"
    }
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
    
    return ''.join(password)


def generate_daily_password(uid: str, target_date: Optional[date] = None) -> str:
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


# ═══════════════════════════════════════════════════════════════════════════
#  NEW USER SIGNUP
# ═══════════════════════════════════════════════════════════════════════════

def signup_new_user(email: str, full_name: Optional[str] = None, department: Optional[str] = None) -> Dict[str, Any]:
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
    if not email.lower().endswith('@kmit.edu.in'):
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
    
    if not is_configured():
        return {
            "success": False,
            "error": "Database not configured. Please contact administrator.",
            "uid": None,
            "email": email,
            "password": None,
        }
    
    supabase = get_supabase_client()
    
    try:
        # Check if email already exists
        existing = supabase.table("forensic_users").select("uid").eq("email", email).execute()
        if existing.data:  # type: ignore
            return {
                "success": False,
                "error": "Email already registered. Please login with your UID.",
                "uid": existing.data[0].get("uid"),  # type: ignore
                "email": email,
                "password": None,
            }
        
        # Generate unique UID by calling database function
        uid_result = supabase.rpc("generate_uid").execute()
        new_uid = uid_result.data  # type: ignore
        
        # Generate initial random password
        password = generate_random_password()
        password_hash = generate_password_hash(password, method='pbkdf2:sha256')
        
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
        
        result = supabase.table("forensic_users").insert(user_data).execute()
        
        # Log password generation (optional)
        supabase.table("forensic_password_logs").insert({
            "uid": new_uid,
            "used": False
        }).execute()
        
        # Send credentials via email (if configured)
        email_sent = False
        email_message = ""
        if EMAIL_ENABLED:
            email_result = send_credentials_email(
                to_email=email,
                uid=new_uid,  # type: ignore
                password=password,
                full_name=full_name
            )
            email_sent = email_result.get("success", False)
            email_message = email_result.get("message", "")
        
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
        return {
            "success": False,
            "error": f"Signup failed: {str(e)}",
            "uid": None,
            "email": email,
            "password": None,
        }


# ═══════════════════════════════════════════════════════════════════════════
#  EXISTING USER LOGIN
# ═══════════════════════════════════════════════════════════════════════════

def login_existing_user(uid: str) -> Dict[str, Any]:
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
        print(f"[TEST MODE] ✅ Test user login: {uid.upper()}")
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
        return {
            "success": False,
            "error": "Database not configured. Please contact administrator.",
            "uid": uid,
            "email": None,
            "full_name": None,
        }
    
    supabase = get_supabase_client()
    
    try:
        # Fetch user by UID
        result = supabase.table("forensic_users").select("*").eq("uid", uid.upper()).execute()
        
        if not result.data:  # type: ignore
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
                last_login_time = datetime.fromisoformat(last_login.replace('Z', '+00:00'))
                time_since_last_request = datetime.utcnow() - last_login_time.replace(tzinfo=None)
                
                # Prevent requesting password more than once per hour
                cooldown_minutes = 60  # 1 hour cooldown
                if time_since_last_request.total_seconds() < (cooldown_minutes * 60):
                    minutes_remaining = cooldown_minutes - int(time_since_last_request.total_seconds() / 60)
                    return {
                        "success": False,
                        "error": f"Password already sent recently. Please wait {minutes_remaining} minutes before requesting again.",
                        "uid": uid,
                        "email": user.get("email"),  # type: ignore
                        "full_name": user.get("full_name"),  # type: ignore
                        "cooldown_remaining": minutes_remaining
                    }
            except (ValueError, AttributeError):
                # If timestamp parsing fails, proceed anyway (first time request)
                pass
        
        # Generate new random password
        password = generate_random_password()
        
        # Hash the password for storage
        password_hash = generate_password_hash(password, method='pbkdf2:sha256')
        
        # Store password hash in database
        supabase.table("forensic_users").update({
            "current_password_hash": password_hash,
            "password_updated_at": datetime.utcnow().isoformat()
        }).eq("uid", uid.upper()).execute()
        
        # Send plain password to user's email
        if EMAIL_ENABLED:
            email_result = send_credentials_email(
                to_email=user.get("email"),  # type: ignore
                uid=uid.upper(),
                password=password,
                full_name=user.get("full_name")  # type: ignore
            )
            if not email_result.get("success"):
                return {
                    "success": False,
                    "error": "Failed to send email. Please try again.",
                    "uid": uid,
                    "email": user.get("email"),  # type: ignore
                    "full_name": user.get("full_name"),  # type: ignore
                }
        
        # Update last login time
        supabase.table("forensic_users").update({
            "last_login": datetime.utcnow().isoformat()
        }).eq("uid", uid.upper()).execute()
        
        # Log password generation
        supabase.table("forensic_password_logs").insert({
            "uid": uid.upper(),
            "used": True
        }).execute()
        
        return {
            "success": True,
            "uid": user.get("uid"),  # type: ignore
            "email": user.get("email"),  # type: ignore
            "full_name": user.get("full_name"),  # type: ignore
            "department": user.get("department"),  # type: ignore
            "message": f"Password sent to {user.get('email')}! Check your inbox.",  # type: ignore
            "error": None,
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": f"Login failed: {str(e)}",
            "uid": uid,
            "email": None,
            "full_name": None,
        }


# ═══════════════════════════════════════════════════════════════════════════
#  VERIFY PASSWORD
# ═══════════════════════════════════════════════════════════════════════════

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
    # Check test credentials first (if test mode is enabled)
    if TEST_MODE_ENABLED and uid.upper() in TEST_CREDENTIALS:
        test_user = TEST_CREDENTIALS[uid.upper()]
        is_valid = password == test_user["password"]
        if is_valid:
            print(f"[TEST MODE] ✅ Test credential verified: {uid.upper()}")
        return is_valid
    
    # Check if Supabase is configured
    try:
        from .supabase_client import is_configured
    except ImportError:
        from supabase_client import is_configured
    
    if not is_configured():
        return False
    
    try:
        supabase = get_supabase_client()
        # Fetch user's stored password hash
        result = supabase.table("forensic_users").select("current_password_hash").eq("uid", uid.upper()).execute()
        
        if not result.data:  # type: ignore
            return False
        
        user = result.data[0]  # type: ignore
        stored_hash = user.get("current_password_hash")
        
        if not stored_hash:
            return False
        
        # Verify password against stored hash
        return check_password_hash(stored_hash, password)
    except Exception:
        return False


# ═══════════════════════════════════════════════════════════════════════════
#  UTILITY FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════

def get_user_by_uid(uid: str) -> Optional[Dict[str, Any]]:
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
            "is_test_user": True
        }
    
    try:
        from .supabase_client import is_configured, get_supabase_client
    except ImportError:
        from supabase_client import is_configured, get_supabase_client
    
    if not is_configured():
        return None
    
    try:
        supabase = get_supabase_client()
        result = supabase.table("forensic_users").select("*").eq("uid", uid.upper()).execute()
        return result.data[0] if result.data else None  # type: ignore
    except Exception:
        return None


def get_user_by_email(email: str) -> Optional[Dict[str, Any]]:
    """Fetch user details by email."""
    try:
        from .supabase_client import is_configured, get_supabase_client
    except ImportError:
        from supabase_client import is_configured, get_supabase_client
    
    if not is_configured():
        return None
    
    try:
        supabase = get_supabase_client()
        result = supabase.table("forensic_users").select("*").eq("email", email.lower()).execute()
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
        supabase.table("forensic_users").update({"is_active": False}).eq("uid", uid.upper()).execute()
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
        print(f"\n3. Testing Password Verification...")
        is_valid = verify_password(uid, login_result["password"])
        print(f"   Password valid: {is_valid}")
    
    print("\n" + "═" * 80)
