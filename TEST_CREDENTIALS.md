# 🔐 Permanent Test Credentials

## Overview
This document contains permanent test credentials for the Forensic Analysis Platform that **never expire** and remain valid 24/7 for testing purposes.

---

## 📋 Test User Accounts

### 1. Test Admin User
- **UID**: `FORN000001`
- **Password**: `Test@1234`
- **Email**: test.admin@kmit.edu.in
- **Department**: Forensics Department
- **Use Case**: Administrator/Investigator testing

### 2. Test Regular User
- **UID**: `FORN000002`
- **Password**: `Test@5678`
- **Email**: test.user@kmit.edu.in
- **Department**: Computer Science
- **Use Case**: Regular user testing

### 3. Demo Account
- **UID**: `FORN999999`
- **Password**: `Demo@2024`
- **Email**: demo@kmit.edu.in
- **Department**: Demo Department
- **Use Case**: Public demonstrations

---

## 🚀 Quick Start

### Option 1: Using Built-in Test Mode (Recommended)
**No setup required!** Just use the credentials above to login. The backend automatically recognizes these test UIDs and validates them without database queries.

1. Go to: http://localhost:5173
2. Enter UID (e.g., `FORN000001`)
3. Enter Password (e.g., `Test@1234`)
4. Click Login ✅

### Option 2: Add to Supabase Database
If you want these users in your Supabase database for full features:

1. Open your Supabase SQL Editor: https://app.supabase.com
2. Copy and paste the contents of `config/insert_test_users.sql`
3. Click **Run** to execute the SQL
4. Test users are now in your database!

---

## 🔧 For Developers

### Password Hash Generation
To regenerate password hashes (if needed):
```powershell
python scripts/generate_test_credentials.py
```

### Customizing Test Credentials
Edit `scripts/generate_test_credentials.py` to add/modify test users, then run the script to generate new hashes.

### Security Note
⚠️ **These are test credentials only!** 
- Do NOT use in production
- Do NOT share publicly
- Change or disable before deploying live

---

## 📝 Technical Details

- **Password Expiry**: Set to 2099-12-31 (effectively never expires)
- **Hashing Method**: pbkdf2:sha256 with 600,000 iterations
- **Password Update Cooldown**: Bypassed for test users
- **Email Verification**: Not required for test users

---

## ✅ Verification

After setup, verify test users:
```sql
SELECT uid, email, full_name, is_active 
FROM forensic_users 
WHERE uid IN ('FORN000001', 'FORN000002', 'FORN999999');
```

---

## 🔄 Reset Test Credentials

To reset a test user's password back to default:
1. Run the SQL script again (uses `ON CONFLICT` to update)
2. Or manually update in Supabase dashboard

---

**Last Updated**: Generated automatically on 2026-03-09
