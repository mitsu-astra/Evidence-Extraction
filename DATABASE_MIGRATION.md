# 🔄 Database Migration Guide

This guide covers migrating your Supabase database from the old KMIT schema to the new Forensic platform schema.

---

## 📋 Table of Contents
1. [Fresh Installation](#fresh-installation-no-existing-data)
2. [Migration with Existing Data](#migration-with-existing-data)
3. [Update Environment Variables](#update-environment-variables)
4. [Verify Migration](#verify-migration)
5. [Rollback (If Needed)](#rollback-if-needed)

---

## 🆕 Fresh Installation (No Existing Data)

Use this if you're setting up the database for the first time or have no existing users.

### Step 1: Access Supabase SQL Editor

1. Go to [https://supabase.com/dashboard](https://supabase.com/dashboard)
2. Select your project
3. Click **"SQL Editor"** in the left sidebar
4. Click **"New Query"**

### Step 2: Run the Schema

Copy the entire contents of `config/forensic_auth_schema.sql` and paste into the SQL editor:

```sql
-- Copy from: config/forensic_auth_schema.sql
```

Click **"Run"** (or press `Ctrl+Enter`)

### Step 3: Verify Tables Created

Run this query to confirm:

```sql
SELECT table_name 
FROM information_schema.tables 
WHERE table_schema = 'public' 
  AND table_name IN ('forensic_users', 'forensic_password_logs');
```

You should see:
- `forensic_users`
- `forensic_password_logs`

---

## 🔄 Migration with Existing Data

Use this if you have existing users in old `kmit_users` table.

### Step 1: Backup Existing Data

```sql
-- Create backup table
CREATE TABLE kmit_users_backup AS 
SELECT * FROM kmit_users;

CREATE TABLE kmit_password_logs_backup AS 
SELECT * FROM kmit_password_logs;
```

### Step 2: Create New Tables

Run the `config/forensic_auth_schema.sql` file (it uses `IF NOT EXISTS` so won't conflict).

### Step 3: Migrate Data

```sql
-- Migrate users (KMIT → FORN UID prefix)
INSERT INTO forensic_users (uid, email, full_name, department, created_at, last_login, is_active)
SELECT 
    REPLACE(uid, 'KMIT', 'FORN') as uid,  -- Change UID prefix
    email,
    full_name,
    department,
    created_at,
    last_login,
    is_active
FROM kmit_users
ON CONFLICT (email) DO NOTHING;  -- Skip duplicates

-- Migrate password logs
INSERT INTO forensic_password_logs (uid, generated_at, used)
SELECT 
    REPLACE(uid, 'KMIT', 'FORN') as uid,  -- Change UID prefix
    generated_at,
    used
FROM kmit_password_logs
WHERE uid IN (SELECT uid FROM forensic_users)
ON CONFLICT DO NOTHING;
```

### Step 4: Verify Migration

```sql
-- Check user count matches
SELECT 
    (SELECT COUNT(*) FROM kmit_users) as old_count,
    (SELECT COUNT(*) FROM forensic_users) as new_count;

-- Sample check: compare a few users
SELECT 'OLD' as source, uid, email, full_name FROM kmit_users LIMIT 3
UNION ALL
SELECT 'NEW' as source, uid, email, full_name FROM forensic_users LIMIT 3;
```

### Step 5: Drop Old Tables (CAREFUL!)

**⚠️ Only after confirming data is migrated correctly:**

```sql
-- Drop old tables (NO UNDO!)
DROP TABLE IF EXISTS kmit_password_logs CASCADE;
DROP TABLE IF EXISTS kmit_users CASCADE;
```

---

## ⚙️ Update Environment Variables

Edit your `.env` file (or create from `.env.example`):

```bash
# ──────────────────────────────────────────────────────────────────
# Forensic Platform Authentication
# ──────────────────────────────────────────────────────────────────

# Password generation salt (REQUIRED - change this!)
FORENSIC_PASSWORD_SALT=your_secret_salt_2026_ABC123

# Email domain (defaults to @kmit.edu.in)
ALLOWED_EMAIL_DOMAIN=@kmit.edu.in

# Institution name (for branding)
INSTITUTION_NAME=KMIT

# UID prefix (defaults to FORN)
UID_PREFIX=FORN

# ──────────────────────────────────────────────────────────────────
# Supabase (Required)
# ──────────────────────────────────────────────────────────────────

SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-anon-key
```

### Required Variables:
- ✅ `FORENSIC_PASSWORD_SALT` - **Must be set** for password generation
- ✅ `SUPABASE_URL` - Your Supabase project URL
- ✅ `SUPABASE_KEY` - Your Supabase anonymous key

### Optional Variables:
- `ALLOWED_EMAIL_DOMAIN` - Defaults to `@kmit.edu.in`
- `INSTITUTION_NAME` - Defaults to `KMIT`
- `UID_PREFIX` - Defaults to `FORN`

---

## ✅ Verify Migration

### Test 1: Python Import Test

```powershell
# Navigate to project root
cd C:\Users\Dell\Desktop\Evidence-Extraction

# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Test auth module
python -c "from backend.services.forensic_auth import signup_new_user, login_existing_user; print('✅ Auth module loaded')"
```

### Test 2: Database Connection

```powershell
python -c "from backend.services.supabase_client import get_supabase_client; client = get_supabase_client(); result = client.table('forensic_users').select('*').limit(1).execute(); print('✅ Database connected:', len(result.data), 'users')"
```

### Test 3: Signup (via Python)

```python
from backend.services.forensic_auth import signup_new_user

result = signup_new_user(
    email="test@kmit.edu.in",
    full_name="Test User",
    department="CSE"
)

print(result)
# Expected: {'success': True, 'uid': 'FORN123456', ...}
```

### Test 4: Web App Endpoints

Start the web app:

```powershell
cd backend\web
python forensic_web_app.py
```

Then test with `curl` or browser:

```powershell
# Test signup endpoint
curl -X POST http://localhost:5001/api/auth/forensic/signup `
  -H "Content-Type: application/json" `
  -d '{\"email\": \"student@kmit.edu.in\", \"full_name\": \"John Doe\", \"department\": \"CSE\"}'

# Check if user exists
curl http://localhost:5001/api/auth/forensic/user/student@kmit.edu.in
```

---

## 🔙 Rollback (If Needed)

If something goes wrong during migration:

### Option 1: Restore from Backup

```sql
-- Drop new tables
DROP TABLE IF EXISTS forensic_password_logs CASCADE;
DROP TABLE IF EXISTS forensic_users CASCADE;

-- Restore from backup
CREATE TABLE kmit_users AS SELECT * FROM kmit_users_backup;
CREATE TABLE kmit_password_logs AS SELECT * FROM kmit_password_logs_backup;
```

### Option 2: Supabase Point-in-Time Recovery

1. Go to Supabase Dashboard → **Database** → **Backups**
2. Select a backup before migration
3. Click **"Restore"**

---

## 📊 Schema Comparison

| **Old Schema (KMIT)**      | **New Schema (Forensic)**     | **Change**              |
|----------------------------|-------------------------------|-------------------------|
| `kmit_users`               | `forensic_users`              | Table renamed           |
| `kmit_password_logs`       | `forensic_password_logs`      | Table renamed           |
| `uid` (KMIT123456)         | `uid` (FORN123456)            | UID prefix changed      |
| `@kmit.edu.in` (hardcoded) | `ALLOWED_EMAIL_DOMAIN` (env)  | Now configurable        |
| N/A                        | `INSTITUTION_NAME` (env)      | New: institution name   |
| `KMIT_PASSWORD_SALT`       | `FORENSIC_PASSWORD_SALT`      | Env var renamed         |

---

## 🎯 Quick Start (TL;DR)

```bash
# 1. Run in Supabase SQL Editor
config/forensic_auth_schema.sql

# 2. Update .env file
FORENSIC_PASSWORD_SALT=your_secret_here
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_KEY=your_key_here

# 3. Test
python -c "from backend.services.forensic_auth import signup_new_user; print('✅ Ready')"

# 4. Start app
cd backend\web
python forensic_web_app.py
```

---

## 🆘 Troubleshooting

### Error: "Table already exists"
**Cause:** Old `kmit_users` table still exists  
**Fix:** Rename it first: `ALTER TABLE kmit_users RENAME TO kmit_users_old;`

### Error: "email_domain_check constraint failed"
**Cause:** Email doesn't end with `@kmit.edu.in`  
**Fix:** Either use correct domain or modify constraint in SQL

### Error: "FORENSIC_PASSWORD_SALT not set"
**Cause:** Missing environment variable  
**Fix:** Add to `.env` file: `FORENSIC_PASSWORD_SALT=your_secret_salt`

### Error: "Module 'forensic_auth' not found"
**Cause:** Old imports still reference `kmit_auth`  
**Fix:** Update imports: `from backend.services.forensic_auth import ...`

---

## 📞 Support

- **Documentation:** See [MIGRATION_GUIDE.md](MIGRATION_GUIDE.md)
- **Schema File:** [config/forensic_auth_schema.sql](config/forensic_auth_schema.sql)
- **Auth Module:** [backend/services/forensic_auth.py](backend/services/forensic_auth.py)
- **API Reference:** [docs/api/README.md](docs/api/README.md)

---

**Last Updated:** March 8, 2026  
**Migration Version:** KMIT → Forensic v1.0
