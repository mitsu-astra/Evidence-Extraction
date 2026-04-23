# 🔄 Database Migration Guide

This guide covers setting up the Supabase database for the Forensic Analysis Platform.

---

## 📋 Table of Contents
1. [Fresh Installation](#fresh-installation)
2. [Required Tables](#required-tables)
3. [Environment Variables](#environment-variables)
4. [Verify Setup](#verify-setup)
5. [Troubleshooting](#troubleshooting)

---

## 🆕 Fresh Installation

### Step 1: Access Supabase SQL Editor

1. Go to [https://supabase.com/dashboard](https://supabase.com/dashboard)
2. Select your project
3. Click **"SQL Editor"** in the left sidebar
4. Click **"New Query"**

### Step 2: Create Auth Tables

Run the `config/forensic_auth_schema.sql` file to create the authentication tables:

```sql
-- Copy from: config/forensic_auth_schema.sql
```

### Step 3: Create Case & Report Tables

Run the following SQL to create the tables used by the case management and report system:

```sql
-- Cases table (stores investigation metadata)
CREATE TABLE IF NOT EXISTS forensic_cases (
    id BIGSERIAL PRIMARY KEY,
    case_id UUID DEFAULT gen_random_uuid() NOT NULL UNIQUE,
    case_number TEXT NOT NULL,
    case_name TEXT,
    investigator_uid TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now()
);

-- Forensic reports table (stores analysis results)
CREATE TABLE IF NOT EXISTS forensic_reports (
    id BIGSERIAL PRIMARY KEY,
    analysis_id TEXT NOT NULL UNIQUE,
    image_name TEXT,
    report_data JSONB,
    summary TEXT,
    user_id TEXT,
    case_id TEXT,
    file_count INTEGER DEFAULT 0,
    total_size BIGINT DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT now()
);

-- RAG query history table (stores chat transcripts)
CREATE TABLE IF NOT EXISTS rag_queries (
    id BIGSERIAL PRIMARY KEY,
    analysis_id TEXT NOT NULL,
    query TEXT NOT NULL,
    response TEXT NOT NULL,
    chunks_used INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT now()
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_cases_investigator ON forensic_cases(investigator_uid);
CREATE INDEX IF NOT EXISTS idx_reports_case ON forensic_reports(case_id);
CREATE INDEX IF NOT EXISTS idx_reports_analysis ON forensic_reports(analysis_id);
CREATE INDEX IF NOT EXISTS idx_rag_analysis ON rag_queries(analysis_id);
```

### Step 4: Verify Tables Created

```sql
SELECT table_name 
FROM information_schema.tables 
WHERE table_schema = 'public' 
  AND table_name IN (
    'forensic_users', 
    'forensic_password_logs',
    'forensic_cases',
    'forensic_reports',
    'rag_queries'
  );
```

You should see all 5 tables listed.

---

## 📊 Required Tables

| Table | Purpose |
|-------|---------|
| `forensic_users` | User accounts (UID, email, name, department) |
| `forensic_password_logs` | Password generation history |
| `forensic_cases` | Investigation cases with case number and investigator |
| `forensic_reports` | Full analysis results JSON, linked to case_id |
| `rag_queries` | RAG chat transcripts (query + response), linked to analysis_id |

### Key Relationships

```
forensic_users.uid ──→ forensic_cases.investigator_uid
forensic_cases.case_id ──→ forensic_reports.case_id
forensic_reports.analysis_id ──→ rag_queries.analysis_id
```

---

## ⚙️ Environment Variables

Edit your `.env` file (or create from `.env.example`):

```bash
# ──────────────────────────────────────────────────────────────────
# Supabase (Required)
# ──────────────────────────────────────────────────────────────────
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key

# ──────────────────────────────────────────────────────────────────
# Forensic Platform Authentication
# ──────────────────────────────────────────────────────────────────
FORENSIC_PASSWORD_SALT=your_secret_salt_2026_ABC123
ALLOWED_EMAIL_DOMAIN=@kmit.edu.in
INSTITUTION_NAME=KMIT
UID_PREFIX=FORN
```

### Required Variables:
- ✅ `SUPABASE_URL` — Your Supabase project URL
- ✅ `SUPABASE_KEY` — Your Supabase anonymous key
- ✅ `SUPABASE_SERVICE_ROLE_KEY` — Service role key (bypasses RLS for backend operations)
- ✅ `FORENSIC_PASSWORD_SALT` — **Must be set** for password generation

### Optional Variables:
- `ALLOWED_EMAIL_DOMAIN` — Defaults to `@kmit.edu.in`
- `INSTITUTION_NAME` — Defaults to `KMIT`
- `UID_PREFIX` — Defaults to `FORN`

> ⚠️ **Important:** The backend prioritizes `SUPABASE_SERVICE_ROLE_KEY` over `SUPABASE_KEY` for database operations to bypass Row-Level Security (RLS). Without the service role key, case creation and report storage will fail with permission errors.

---

## ✅ Verify Setup

### Test 1: Database Connection

```powershell
cd C:\Projects\RTRP\Evidence-Extraction
.\.venv\Scripts\Activate.ps1

python -c "from backend.services.supabase_client import is_configured; print('✅ Configured' if is_configured() else '❌ Not configured')"
```

### Test 2: Auth Module

```powershell
python -c "from backend.services.forensic_auth import signup_new_user, login_existing_user; print('✅ Auth module loaded')"
```

### Test 3: Web App Endpoints

Start the web app and test:

```bash
# Start backend
python backend/web/forensic_web_app.py

# Test case listing endpoint
curl http://localhost:5001/api/supabase/cases/FORN000001

# Test Supabase status
curl http://localhost:5001/api/supabase/status
```

---

## 🆘 Troubleshooting

### Error: "Supabase not configured"
**Cause:** Missing or invalid `SUPABASE_URL` / `SUPABASE_KEY` in `.env`  
**Fix:** Verify both values are set and the project URL is correct

### Error: "permission denied for table forensic_cases"
**Cause:** Using anon key instead of service role key  
**Fix:** Add `SUPABASE_SERVICE_ROLE_KEY` to your `.env` file

### Error: "FORENSIC_PASSWORD_SALT not set"
**Cause:** Missing environment variable  
**Fix:** Add to `.env` file: `FORENSIC_PASSWORD_SALT=your_secret_salt`

### Error: "Table does not exist"
**Cause:** SQL migrations not run  
**Fix:** Run the CREATE TABLE statements from Step 3 in Supabase SQL Editor

### History page shows "Loading Archives" forever
**Cause:** UID not found in localStorage or Supabase not configured  
**Fix:** Log out and log back in to refresh the stored UID

---

## 📞 Support

- **Schema File:** [config/forensic_auth_schema.sql](config/forensic_auth_schema.sql)
- **Auth Module:** [backend/services/forensic_auth.py](backend/services/forensic_auth.py)
- **Database Client:** [backend/services/supabase_client.py](backend/services/supabase_client.py)
- **API Reference:** [docs/api/](docs/api/)

---

**Last Updated:** April 23, 2026  
**Version:** 2.0 — Includes case management, report storage, and RAG history tables
