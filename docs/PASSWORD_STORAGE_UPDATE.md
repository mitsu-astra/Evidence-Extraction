# Password Storage Update - Authentication Changes

## What Changed

The authentication system has been updated to **store password hashes in the database** instead of generating passwords deterministically.

## New Flow

### 1. **Password Generation & Storage**
When a user requests login credentials:
- System generates a **random 10-character password** (e.g., `Kf8@mN2!pQ`)
- Password is **hashed using PBKDF2-SHA256**
- Hash is **stored in `forensic_users.current_password_hash`**
- Plain password is **sent via email to the user**

### 2. **Rate Limiting**
- Users can only request password **once per hour**
- Prevents email spam and abuse
- Cooldown tracked via `last_login` timestamp

### 3. **Password Verification**
When user attempts to login:
- System retrieves **stored hash from database**
- Compares entered password against hash using **`check_password_hash()`**
- No deterministic generation - each password is unique

## Database Updates Required

### For Existing Installations:
Run this SQL in your Supabase SQL Editor:

```sql
-- Add password storage columns
ALTER TABLE forensic_users 
ADD COLUMN IF NOT EXISTS current_password_hash TEXT,
ADD COLUMN IF NOT EXISTS password_updated_at TIMESTAMP WITH TIME ZONE;

CREATE INDEX IF NOT EXISTS idx_forensic_users_password_updated 
ON forensic_users(password_updated_at);
```

**File:** `config/add_password_storage_columns.sql`

### For New Installations:
The main schema file already includes these columns:

**File:** `config/forensic_auth_schema.sql`

## Security Improvements

✅ **Passwords are hashed** - Never stored in plain text  
✅ **Random passwords** - No predictable patterns  
✅ **Rate limiting** - 1 request per hour  
✅ **Email delivery only** - Password never displayed on screen  
✅ **Hash verification** - Secure comparison using Werkzeug  

## Code Changes

### Backend (`backend/services/forensic_auth.py`):
- Added `generate_random_password()` - Creates secure random passwords
- Updated `login_existing_user()` - Now stores hash before emailing
- Updated `verify_password()` - Checks against stored hash
- Updated `signup_new_user()` - Stores initial password hash

### Password Format:
- **Length:** 10 characters
- **Contains:** Uppercase, lowercase, digits, special chars
- **Example:** `Kf8@mN2!pQ`

## How to Apply

1. **Run SQL migration** in Supabase:
   ```bash
   # Copy contents of config/add_password_storage_columns.sql
   # Paste into Supabase SQL Editor
   # Execute
   ```

2. **Restart backend service:**
   ```bash
   # Close Backend terminal
   .\START_ALL.bat
   ```

3. **Test authentication:**
   - Signup new user → Check email for password
   - Login with UID → Click "SEND PASSWORD TO EMAIL"
   - Check email → Enter password → Login

## Backward Compatibility

The old `generate_daily_password()` function still exists but now just calls `generate_random_password()` for backward compatibility. All new authentications use the database-stored hashes.
