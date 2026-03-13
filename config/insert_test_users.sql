-- ═══════════════════════════════════════════════════════════════════════════
-- INSERT PERMANENT TEST USERS FOR FORENSIC PLATFORM
-- ═══════════════════════════════════════════════════════════════════════════
-- Run this in your Supabase SQL Editor to create test accounts
-- These accounts have permanent passwords that never expire
-- ═══════════════════════════════════════════════════════════════════════════

-- Helper function to hash passwords (using pbkdf2:sha256)
-- Note: Replace these hashes with actual hashed values from Python
-- Generate hash in Python: from werkzeug.security import generate_password_hash
--                          print(generate_password_hash('test123'))

-- ═══════════════════════════════════════════════════════════════════════════
-- TEST USER 1: Admin/Investigator
-- ═══════════════════════════════════════════════════════════════════════════
-- UID: FORN000001
-- Email: test.admin@kmit.edu.in
-- Password: Test@1234
-- ═══════════════════════════════════════════════════════════════════════════

INSERT INTO forensic_users (
    uid,
    email,
    full_name,
    department,
    is_active,
    current_password_hash,
    password_updated_at,
    created_at,
    last_login
) 
VALUES (
    'FORN000001',
    'test.admin@kmit.edu.in',
    'Test Admin User',
    'Forensics Department',
    true,
    'pbkdf2:sha256:600000$GOMKTi3biFi65Moy$9ce5a25f31ff060a21790e7c0bb47df118ad56ad1dc528dcc8add970d0eeb9cc',
    '2099-12-31 23:59:59+00',
    NOW(),
    NULL
)
ON CONFLICT (uid) DO UPDATE SET
    current_password_hash = EXCLUDED.current_password_hash,
    password_updated_at = EXCLUDED.password_updated_at;


-- ═══════════════════════════════════════════════════════════════════════════
-- TEST USER 2: Regular User
-- ═══════════════════════════════════════════════════════════════════════════
-- UID: FORN000002
-- Email: test.user@kmit.edu.in
-- Password: Test@5678
-- ═══════════════════════════════════════════════════════════════════════════

INSERT INTO forensic_users (
    uid,
    email,
    full_name,
    department,
    is_active,
    current_password_hash,
    password_updated_at,
    created_at,
    last_login
) 
VALUES (
    'FORN000002',
    'test.user@kmit.edu.in',
    'Test Regular User',
    'Computer Science',
    true,
    'pbkdf2:sha256:600000$ytfpJ4XfYjSXuoFs$837e63018272552c573a6a529b29158b53703455cabfe7a54eb72b64f5fce4a2',
    '2099-12-31 23:59:59+00',
    NOW(),
    NULL
)
ON CONFLICT (uid) DO UPDATE SET
    current_password_hash = EXCLUDED.current_password_hash,
    password_updated_at = EXCLUDED.password_updated_at;


-- ═══════════════════════════════════════════════════════════════════════════
-- TEST USER 3: Demo Account
-- ═══════════════════════════════════════════════════════════════════════════
-- UID: FORN999999
-- Email: demo@kmit.edu.in  
-- Password: Demo@2024
-- ═══════════════════════════════════════════════════════════════════════════

INSERT INTO forensic_users (
    uid,
    email,
    full_name,
    department,
    is_active,
    current_password_hash,
    password_updated_at,
    created_at,
    last_login
) 
VALUES (
    'FORN999999',
    'demo@kmit.edu.in',
    'Demo User Account',
    'Demo Department',
    true,
    'pbkdf2:sha256:600000$v6BTyLD6HDtW2SM2$f3aa53caf18dde0ac919d12e1c893ea51e8e4e880c536b3d708bff805599979e',
    '2099-12-31 23:59:59+00',
    NOW(),
    NULL
)
ON CONFLICT (uid) DO UPDATE SET
    current_password_hash = EXCLUDED.current_password_hash,
    password_updated_at = EXCLUDED.password_updated_at;


-- ═══════════════════════════════════════════════════════════════════════════
-- VERIFY TEST USERS
-- ═══════════════════════════════════════════════════════════════════════════

SELECT 
    uid,
    email,
    full_name,
    department,
    is_active,
    created_at,
    'Password is permanent (expires 2099)' as note
FROM forensic_users
WHERE uid IN ('FORN000001', 'FORN000002', 'FORN999999')
ORDER BY uid;
