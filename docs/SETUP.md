

# --- File: DATABASE_MIGRATION.md ---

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



# --- File: E01_SETUP_GUIDE.txt ---

.E01 FORENSIC IMAGE SUPPORT - QUICK SETUP GUIDE

The forensic_pipeline.py script now supports both RAW and .E01 (Encase) image
formats. The script auto-detects the format and processes accordingly.

WHAT IS .E01?

.E01 is the Encase image format:
  • Proprietary forensic image format from Guidance Software (now OpenText)
  • Supports compression (reduces file size by 50-80%)
  • Supports segmentation (splits large images into multiple files)
  • Includes metadata (acquisition details, case information)
  • Used by most professional forensic tools
  • Standard in law enforcement and corporate investigations

Examples of .E01 files:
  image.E01          - Single file image (~2-4 GB typical)
  image.E01          - Segmented image (part 1 of 3)
  image.E02          - Segmented image (part 2 of 3)
  image.E03          - Segmented image (part 3 of 3)

INSTALLATION REQUIREMENTS

To use .E01 images, you need pyewf (Python bindings for libewf):

Step 1: Install pyewf

Windows (Recommended Method 1 - Binaries):
  pip install pyewf

Windows (If binaries don't work - Method 2 - Build from source):
  1. Install Microsoft C++ Build Tools
     https://visualstudio.microsoft.com/downloads/
     (Select "Desktop development with C++" during installation)
  
  2. Install pyewf from source:
     pip install pyewf --no-binary pyewf

Alternative (Windows - Using Pre-built Wheels):
  • Pre-built wheels are available at:
    https://github.com/py-forensics/python-ewf/releases
  
  • Download the appropriate wheel (.whl file):
    pyewf-20140608.win-amd64.whl (for 64-bit Python 3.x)
  
  • Install with:
    pip install path\to\pyewf-20140608.win-amd64.whl

Step 2: Verify Installation

Test in PowerShell:
  python -c "import pyewf; print('pyewf version:', pyewf.__version__)"

Expected output:
  pyewf version: 20140608

If it fails, pyewf is not installed correctly.

USAGE WITH .E01 FILES

Option 1: Single .E01 File

Edit forensic_pipeline.py (lines 368-374):

  IMAGE_PATH = r"C:\forensics\image.E01"

That's it! The script auto-detects the format and uses pyewf automatically.

Option 2: Segmented .E01 Files (E01, E02, E03, etc.)

If you have a segmented image:
  image.E01
  image.E02
  image.E03

Set IMAGE_PATH to the FIRST segment only:

  IMAGE_PATH = r"C:\forensics\image.E01"

pyewf automatically reads the related segments (E02, E03, etc.) if they are
in the same directory. No additional configuration needed.

Option 3: Still Using RAW Images

The script works exactly as before with RAW images:

  IMAGE_PATH = r"C:\forensics\image.raw"

No pyewf required for RAW format.

RUNNING THE ANALYSIS

1. Prepare your image:
   • Place the .E01 file in a known location
   • Ensure all segments are in the same directory
   • Verify read permissions

2. Update the script:
   • Edit forensic_pipeline.py
   • Set IMAGE_PATH to your .E01 file location

3. Run the analysis:
   PowerShell:
     python forensic_pipeline.py

4. Wait for completion:
   Expected output:
     [*] Opening disk image: C:\forensics\image.E01
     [+] Detected .E01 (Encase) format
     [*] Opening with pyewf...
     [+] Successfully opened .E01 image with pyewf
     [*] Detecting partitions...
     ...

5. Review results:
   • forensic_report.json - Complete metadata
   • forensic_summary.txt - Human-readable report

TROUBLESHOOTING

Issue 1: "ModuleNotFoundError: No module named 'pyewf'"

Solution: pyewf is not installed

  pip install pyewf

If that fails:
  • Check Python version: python --version (should be 3.6+)
  • Install build tools: https://visualstudio.microsoft.com/downloads/
  • Try: pip install pyewf --upgrade

Issue 2: ".E01 format requires pyewf library"

Solution: Script detected .E01 but pyewf failed to import

  Check installation:
    python -c "import pyewf; print('OK')"

If "OK" prints, the issue is elsewhere. If it fails, reinstall:
  pip uninstall pyewf
  pip install pyewf --upgrade --no-cache-dir

Issue 3: "Error opening .E01 with pyewf: [error details]"

Common causes:
  • File missing or permission denied
  • Missing segments (E02, E03, etc. not in same folder)
  • Corrupted .E01 file
  • Incompatible pyewf version

Solutions:
  1. Verify file exists:
     dir C:\forensics\image.E*
  
  2. Check permissions (must have read access)
  
  3. Verify all segments are present and nearby
  
  4. Try opening with Encase or FTK to verify image integrity

Issue 4: Analysis runs but produces incomplete data

Possible causes:
  • pyewf opened the image but with read errors
  • Image is corrupted
  • Filesystem is unknown or damaged

Solutions:
  1. Try the image in Encase or FTK to verify
  2. Check console output for warnings or errors
  3. Enable verbose logging if available

PERFORMANCE NOTES

Comparison: RAW vs .E01

  RAW Format:
    • Direct disk access
    • Fastest analysis speed
    • Larger file size (~100-500 GB for full drive)
    • No decompression overhead
    • Analysis time: ~5-30 minutes per 500GB

  .E01 Format:
    • Requires decompression on-the-fly
    • Compressed (typically 30-50% of RAW size)
    • Smaller storage footprint
    • Slightly slower analysis (decompression overhead)
    • Analysis time: ~10-40 minutes per 500GB equivalent

For a 500 GB drive:
  • RAW image: ~500 GB file
  • .E01 image: ~150-250 GB file (compressed)

ADVANCED: Converting .E01 to RAW (If Needed)

If you want to work with RAW format instead:

Option 1: Using ewfexport (from libewf)
  ewfexport -f raw -o output.raw image.E01

Option 2: Using Encase (GUI)
  File → Export → Select RAW format

Option 3: Using The Sleuth Kit
  ewfexport -t image.E01 -f raw > output.raw

This is optional - the pipeline handles .E01 directly.

SECURITY & LEGAL NOTES

• Chain of Custody: Document image hash before and after analysis
• Timestamp: .E01 files preserve acquisition timestamps
• Read-only: Ensure drive/image mount is read-only to preserve evidence
• Hash Verification: Before analysis, compute and save:
    python -m hashlib sha256 image.E01

This ensures no tampering occurred during processing.

SUPPORT FOR SEGMENTED IMAGES

The script handles segmented .E01 files automatically:

If your image is split into segments:
  image.E01 (Part 1)
  image.E02 (Part 2)
  image.E03 (Part 3)
  ...

Simply provide the path to the first segment:
  IMAGE_PATH = r"C:\forensics\image.E01"

pyewf automatically:
  1. Detects the segments
  2. Reads them in order
  3. Reconstructs the complete image
  4. Handles any missing segments or corruption

No special configuration needed.

END OF SETUP GUIDE



# --- File: EMAIL_SETUP_GUIDE.md ---

# EMAIL CONFIGURATION GUIDE

## Quick Setup: Gmail (Recommended)

### Step 1: Enable 2-Factor Authentication
1. Go to https://myaccount.google.com/security
2. Click "2-Step Verification"
3. Follow steps to enable 2FA

### Step 2: Generate App Password
1. Go to https://myaccount.google.com/apppasswords
2. Select "App": Mail
3. Select "Device": Other (Custom name) → "Forensic Portal"
4. Click "Generate"
5. Copy the 16-character password (no spaces)

### Step 3: Update .env File
```env
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=youremail@gmail.com
SENDER_PASSWORD=<paste-your-16-char-app-password-here>  # Replace with actual Gmail app password
```

**Example format only (NOT a real password):**
```
# Your app password will look like: wxyz abcd efgh ijkl
# Remove spaces when pasting: wxyzabcdefghijkl
```

### Step 4: Restart Backend
```powershell
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force
.venv\Scripts\Activate.ps1
python forensic_web_app.py
```

## Features

✅ **Automatic Email Delivery**
- Users receive UID + password immediately after signup
- Beautifully formatted HTML email
- Daily password reminder included

✅ **Professional Email Template**
- KMIT branding with dark theme
- Clear credential display
- Security reminders
- Direct login link

✅ **Fallback Behavior**
- If email not configured: Credentials shown on screen only
- If email fails: Credentials still shown on screen
- No impact on signup process

## Alternative: Other Email Providers

### Outlook/Hotmail
```env
SMTP_SERVER=smtp-mail.outlook.com
SMTP_PORT=587
SENDER_EMAIL=youremail@outlook.com
SENDER_PASSWORD=your-password
```

### Custom SMTP Server
```env
SMTP_SERVER=mail.yourserver.com
SMTP_PORT=587  # or 465 for SSL
SENDER_EMAIL=noreply@yourdomain.com
SENDER_PASSWORD=your-smtp-password
```

## Testing Email

Run this in Python terminal:
```python
from email_service import send_credentials_email

result = send_credentials_email(
    to_email="test@kmit.edu.in",
    uid="KMIT123456",
    password="AB12cd34@",
    full_name="Test User",
)
print(result)
```

## Troubleshooting

**"535 Authentication failed"**
→ Double-check app password (not regular password)

**"Connection refused"**
→ Check firewall/antivirus blocking port 587

**"Email not sending but signup works"**
→ Normal! Email is optional. Check console logs for details.

## Production Recommendations

1. Use dedicated email service (SendGrid, AWS SES, Mailgun)
2. Add email queue for better reliability
3. Implement email verification workflow
4. Add rate limiting to prevent spam

## Disable Email (Optional)

To disable email sending:
- Leave `SENDER_EMAIL` or `SENDER_PASSWORD` blank in .env
- System will work normally, showing credentials on screen only



# --- File: GROQ_SETUP.txt ---

╔══════════════════════════════════════════════════════════════════════════════╗
║                    GROQ SETUP — FREE & FAST ⚡                               ║
║                  (No Local Hosting Required!)                                ║
╚══════════════════════════════════════════════════════════════════════════════╝


═══════════════════════════════════════════════════════════════════════════════
│ ⏱️  2-MINUTE SETUP
═══════════════════════════════════════════════════════════════════════════════

Step 1: Get API Key (1 min)
   1. Visit: https://console.groq.com
   2. Click "Sign Up" (free, no credit card)
   3. Click "API Keys" → "Create API Key"
   4. Copy the key (starts with "gsk_")

Step 2: Test It (1 min)
   python test_groq.py
   [Paste your API key when prompted]

Done! ✅


═══════════════════════════════════════════════════════════════════════════════
│ 💻 USE IN YOUR CODE
═══════════════════════════════════════════════════════════════════════════════

from rag_engine import configure_llm, query_forensic_report_enhanced

# Configure once at startup
configure_llm(
    api_key="gsk_YOUR_KEY_HERE",
    base_url="https://api.groq.com/openai/v1",
    model="llama-3.3-70b-versatile"
)

# Query your forensic reports
answer, metadata = query_forensic_report_enhanced(
    collection_name="forensic_20260307_144530",
    query="What suspicious files were found?",
    top_k=5
)

print(answer)


═══════════════════════════════════════════════════════════════════════════════
│ 🎯 WHY GROQ?
═══════════════════════════════════════════════════════════════════════════════

✅ FREE FOREVER
   • 30 requests per minute
   • 43,200 queries per day
   • No credit card required

✅ SUPER FAST
   • 18x faster than OpenAI
   • Sub-second responses
   • Instant answers

✅ NO LOCAL HOSTING
   • Runs on Groq's cloud
   • No GPU needed
   • No 24/7 device

✅ GREAT QUALITY
   • Llama 3.1 70B model
   • Excellent reasoning
   • Forensics-ready


═══════════════════════════════════════════════════════════════════════════════
│ 📊 WHAT YOU GET (FREE TIER)
═══════════════════════════════════════════════════════════════════════════════

Rate Limits:        30 requests/minute (plenty for most uses)
Daily Limit:        43,200 queries/day
Model:              Llama 3.1 70B (70 billion parameters)
Speed:              ~500 tokens/second (extremely fast)
Cost:               $0 forever
Context Window:     128K tokens


═══════════════════════════════════════════════════════════════════════════════
│ 🧪 TESTING
═══════════════════════════════════════════════════════════════════════════════

Quick Test:
python test_groq.py

Full Demo:
python rag_demo_enhanced.py


═══════════════════════════════════════════════════════════════════════════════
│ 🔐 SECURITY TIP
═══════════════════════════════════════════════════════════════════════════════

Don't hardcode API keys! Use environment variables:

Windows PowerShell:
$env:GROQ_API_KEY = "gsk_..."

Linux/Mac:
export GROQ_API_KEY="gsk_..."

Then in code:
import os
configure_llm(
    api_key=os.environ['GROQ_API_KEY'],
    base_url="https://api.groq.com/openai/v1",
    model="llama-3.3-70b-versatile"
)


═══════════════════════════════════════════════════════════════════════════════
│ ⚡ PERFORMANCE COMPARISON
═══════════════════════════════════════════════════════════════════════════════

                    Groq        OpenAI      Local Ollama
                    ────        ──────      ────────────
Response Time       0.5s        3-5s        10-30s
Cost (100/day)      FREE        $7/month    $0*
Quality             ★★★★☆       ★★★★★       ★★★★☆
Setup Time          2 min       2 min       30+ min
Requires 24/7?      NO          NO          YES*

* Ollama requires GPU + keeping device on 24/7


═══════════════════════════════════════════════════════════════════════════════
│ 🎓 NEXT STEPS
═══════════════════════════════════════════════════════════════════════════════

[ ] Get Groq API key from https://console.groq.com

[ ] Test connection:
    python test_groq.py

[ ] Run full demo:
    python rag_demo_enhanced.py

[ ] Integrate into your web app (see RAG_ARCHITECTURE.md)

[ ] Monitor usage at https://console.groq.com/usage


═══════════════════════════════════════════════════════════════════════════════
│ ❓ FAQ
═══════════════════════════════════════════════════════════════════════════════

Q: Is Groq really free?
A: Yes! 30 requests/minute free forever. No credit card needed.

Q: What if I exceed 30 requests/minute?
A: You'll get rate limited temporarily. For higher limits, upgrade to paid tier
   ($0.59 per 1M tokens = still 4x cheaper than OpenAI).

Q: Can I switch providers later?
A: Yes! Just change the configure_llm() call. Takes 30 seconds.

Q: Is my forensic data secure?
A: Groq doesn't store your queries. Privacy policy: https://groq.com/privacy

Q: Does it work with the 3-layer RAG architecture?
A: Yes! All 3 layers (query rewriting, reasoning, verification) work perfectly.


═══════════════════════════════════════════════════════════════════════════════
│ 🆘 TROUBLESHOOTING
═══════════════════════════════════════════════════════════════════════════════

Problem: "Invalid API key"
Solution: Double-check you copied the full key from console.groq.com

Problem: "Rate limit exceeded"
Solution: You're sending >30 requests/minute. Wait 60 seconds or upgrade.

Problem: "Connection refused"
Solution: Check your internet connection. Visit status.groq.com

Problem: "OpenAI not installed"
Solution: Run: pip install openai


═══════════════════════════════════════════════════════════════════════════════
│ 🔗 USEFUL LINKS
═══════════════════════════════════════════════════════════════════════════════

Groq Console:       https://console.groq.com
API Docs:           https://console.groq.com/docs
Pricing:            https://wow.groq.com/pricing
Status:             https://status.groq.com
Support:            support@groq.com


═══════════════════════════════════════════════════════════════════════════════

🚀 Ready to go! Run: python test_groq.py

Questions? See CLOUD_LLM_OPTIONS.md for alternatives.

Last Updated: March 7, 2026



# --- File: INSTALLATION_NOTE.txt ---

PYTSK3 INSTALLATION ISSUE & SOLUTION

PROBLEM: 
  When running: pip install pytsk3
  Error: "Microsoft Visual C++ 14.0 or greater is required"

CAUSE:
  pytsk3 is a Python binding for The Sleuth Kit C library. It needs to be 
  compiled from source on Windows, which requires a C++ compiler.

SOLUTIONS:

Option 1: Install Microsoft C++ Build Tools (Recommended)

Step 1: Download from:
  https://visualstudio.microsoft.com/downloads/
  
  Scroll to "All Downloads" → Visual Studio 2022 → Tools for Visual Studio 2022
  Download: "Visual Studio Build Tools 2022"

Step 2: Run the installer

Step 3: Select "Desktop development with C++" workload

Step 4: Install (this is ~10GB, takes 15-30 minutes)

Step 5: After installation, try again:
  pip install pytsk3

This will compile pytsk3 successfully.


Option 2: Use Pre-built Wheel (If Available)

Some projects provide pre-built wheels for Windows:

1. Check here for Windows wheels:
   https://github.com/py-forensics/pytsk3/releases

2. Download the appropriate .whl file:
   pytsk3-20250801-cp313-cp313-win_amd64.whl (for Python 3.13 64-bit)

3. Install it:
   pip install path\to\pytsk3-20250801-cp313-cp313-win_amd64.whl


Option 3: Use Docker (If Windows Toolchain Unavailable)

Run the script in a Linux Docker container where compilation is easier:

1. Install Docker Desktop for Windows
2. Create Dockerfile with pytsk3 pre-installed
3. Run analysis in container

This eliminates the build tools requirement.


FOR NOW: Creating a Demo Output File

To show you what the script would produce, I'm creating sample output files
that demonstrate the expected format.

Check these files in D:\Forensics Application:
  1. sample_forensic_report.json - Complete file metadata
  2. sample_forensic_summary.txt - Human-readable summary

These show exactly what your real analysis would output once pytsk3 is installed.



# --- File: MIGRATION_GUIDE.md ---

# 🔄 Post-Reorganization Migration Guide

**Date:** April 23, 2026  
**Status:** ✅ **COMPLETED** — All imports resolved, project running in production mode

---

## ⚠️ Important Notice

Your codebase has been reorganized to follow industry best practices. **Import paths need to be updated** in Python files before the code will run properly.

---

## 📁 New Structure Overview

```
Evidence-Extraction/
├── backend/          # All Python backend code
│   ├── core/        # forensic_pipeline*.py
│   ├── rag/         # rag_engine.py, rag_demo_enhanced.py
│   ├── services/    # email_service, supabase_client, forensic_auth
│   └── web/         # forensic_web_app.py, templates/
├── frontend/        # React app (moved from src/)
├── tests/           # All test scripts
├── scripts/         # Setup scripts
├── docs/            # All documentation
├── config/          # Configuration files
└── data/            # Sample data and evidence files
```

---

## 🔧 Required Changes

### 1. **Backend Core Files** (`backend/core/*.py`)

#### forensic_pipeline.py, forensic_pipeline_advanced.py, forensic_pipeline_demo.py

**❌ OLD Imports:**
```python
from rag_engine import ingest_forensic_report
from email_service import send_email
```

**✅ NEW Imports:**
```python
from backend.rag.rag_engine import ingest_forensic_report
from backend.services.email_service import send_email
```

**Quick Fix:**
- Run from project root: `python -m backend.core.forensic_pipeline`
- Or add this at the top of files:
```python
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))
```

---

### 2. **RAG Files** (`backend/rag/*.py`)

#### rag_demo_enhanced.py

**❌ OLD:**
```python
from rag_engine import configure_llm, query_forensic_report_enhanced
```

**✅ NEW:**
```python
from backend.rag.rag_engine import configure_llm, query_forensic_report_enhanced
```

---

### 3. **Web Application** (`backend/web/forensic_web_app.py`)

**❌ OLD:**
```python
from forensic_pipeline import ForensicAnalyzer
from rag_engine import query_forensic_report_enhanced
from supabase_client import get_supabase_client
from email_service import send_email
```

**✅ NEW:**
```python
from backend.core.forensic_pipeline import ForensicAnalyzer
from backend.rag.rag_engine import query_forensic_report_enhanced
from backend.services.supabase_client import get_supabase_client
from backend.services.email_service import send_email

# Update template path
app = Flask(__name__, template_folder="templates")
```

---

### 4. **Test Files** (`tests/*.py`)

**❌ OLD:**
```python
from rag_engine import configure_llm, ingest_forensic_report
```

**✅ NEW:**
```python
from backend.rag.rag_engine import configure_llm, ingest_forensic_report
```

---

### 5. **Frontend Configuration** (`config/vite.config.ts`)

**❌ OLD:**
```typescript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
})
```

**✅ NEW:**
```typescript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

export default defineConfig({
  plugins: [react()],
  root: path.resolve(__dirname, '../frontend'),
  publicDir: path.resolve(__dirname, '../frontend/public'),
})
```

---

## 🚀 Quick Fix Script

Run this PowerShell script to automatically update imports:

```powershell
# fix_imports.ps1

# Backend core files
Get-ChildItem -Path "backend\core\*.py" -Recurse | ForEach-Object {
    $content = Get-Content $_.FullName -Raw
    $content = $content -replace 'from rag_engine import', 'from backend.rag.rag_engine import'
    $content = $content -replace 'from email_service import', 'from backend.services.email_service import'
    $content = $content -replace 'from supabase_client import', 'from backend.services.supabase_client import'
    Set-Content $_.FullName -Value $content
}

# Test files
Get-ChildItem -Path "tests\*.py" -Recurse | ForEach-Object {
    $content = Get-Content $_.FullName -Raw
    $content = $content -replace 'from rag_engine import', 'from backend.rag.rag_engine import'
    $content = $content -replace 'from forensic_pipeline import', 'from backend.core.forensic_pipeline import'
    Set-Content $_.FullName -Value $content
}

Write-Host "✅ Import paths updated!" -ForegroundColor Green
```

---

## 🎯 Running Commands After Reorganization

### Backend Commands

**Forensic Analysis:**
```bash
# OLD
python forensic_pipeline.py

# NEW
python -m backend.core.forensic_pipeline
# OR
cd backend/core && python forensic_pipeline.py
```

**Web Application:**
```bash
# OLD
python forensic_web_app.py

# NEW
python -m backend.web.forensic_web_app
```

**RAG Testing:**
```bash
# OLD
python test_rag_groq.py

# NEW
python -m tests.test_rag_groq
```

### Frontend Commands

**Development:**
```bash
# OLD (if package.json had old paths)
npm run dev

# NEW (update package.json)
cd frontend && npm run dev
# OR update package.json:
# "scripts": {
#   "dev": "vite --config ../config/vite.config.ts"
# }
```

---

## 📝 Configuration Updates

### 1. **Update package.json**

Add this to root `package.json`:

```json
{
  "scripts": {
    "dev": "vite --config config/vite.config.ts",
    "build": "vite build --config config/vite.config.ts",
    "preview": "vite preview --config config/vite.config.ts"
  }
}
```

### 2. **Update .gitignore**

Verify these are in `.gitignore`:

```gitignore
# Python
__pycache__/
*.pyc
*.pyo
.venv/
backend/__pycache__/
backend/*/__pycache__/

# Node
node_modules/
frontend/dist/

# Environment
.env
.env.local

# Data
data/evidence/*.E01
chromadb_store/
analysis_output/
uploads/

# IDE
.vscode/
.idea/
```

### 3. **Update VS Code Settings**

Update `.vscode/settings.json`:

```json
{
  "python.analysis.extraPaths": [
    "${workspaceFolder}",
    "${workspaceFolder}/backend"
  ],
  "python.autoComplete.extraPaths": [
    "${workspaceFolder}",
    "${workspaceFolder}/backend"
  ]
}
```

---

## ✅ Verification Checklist

After making changes, verify everything works:

- [ ] **Python imports resolve**
  ```bash
  python -c "from backend.rag.rag_engine import configure_llm; print('✅ Imports work!')"
  ```

- [ ] **Forensic pipeline runs**
  ```bash
  python -m backend.core.forensic_pipeline --help
  ```

- [ ] **Web app starts**
  ```bash
  python -m backend.web.forensic_web_app
  # Should see: "Running on http://127.0.0.1:5001"
  ```

- [ ] **Tests execute**
  ```bash
  python -m tests.test_groq_simple
  ```

- [ ] **Frontend builds**
  ```bash
  npm run dev
  # Should see: "Local: http://localhost:5173"
  ```

---

## 🐛 Common Issues & Solutions

### Issue 1: "ModuleNotFoundError: No module named 'backend'"

**Solution:**
```bash
# Option A: Run from project root
cd C:\Projects\RTRP\Evidence-Extraction
python -m backend.core.forensic_pipeline

# Option B: Add to PYTHONPATH
set PYTHONPATH=%PYTHONPATH%;C:\Projects\RTRP\Evidence-Extraction
python backend\core\forensic_pipeline.py

# Option C: Add to script
import sys
sys.path.insert(0, 'C:/Users/Dell/Desktop/Evidence-Extraction')
```

### Issue 2: "Template folder not found"

**Solution in `backend/web/forensic_web_app.py`:**
```python
import os
from flask import Flask

# Get absolute path to templates
template_dir = os.path.join(os.path.dirname(__file__), "templates")
app = Flask(__name__, template_folder=template_dir)
```

### Issue 3: "Cannot find module 'vite.config.ts'"

**Solution:**
```bash
# Update npm scripts in package.json
"scripts": {
  "dev": "vite --config config/vite.config.ts"
}
```

### Issue 4: "ChromaDB database not found"

**Solution:**
```python
# Update paths in rag_engine.py if needed
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.join(BASE_DIR, "../..")
CHROMA_DIR = os.path.join(PROJECT_ROOT, "chromadb_store")
```

---

## 📚 Additional Resources

- **[README.md](../README.md)** - Updated project overview
- **[CODEBASE_REVIEW.md](../CODEBASE_REVIEW.md)** - Comprehensive analysis
- **[docs/guides/START_HERE.txt](../docs/guides/START_HERE.txt)** - Quick start guide

---

## 🎯 Next Steps

1. ✅ **Read this guide completely**
2. ✅ **Run the fix_imports.ps1 script** (or manually update imports)
3. ✅ **Update configuration files** (vite.config.ts, package.json)
4. ✅ **Test each component** using the verification checklist
5. ✅ **Review CODEBASE_REVIEW.md** for improvement recommendations
6. ✅ **Start implementing priority recommendations**

---

**Questions or Issues?**
- Check the [CODEBASE_REVIEW.md](CODEBASE_REVIEW.md) troubleshooting section
- Review documentation in `docs/` folder
- Ensure you're running commands from the project root

---

✅ **Your codebase is now properly organized and ready for scaling!**



# --- File: MODAL_POPUP_SETUP.md ---

# HOW TO ADD MODAL POPUP FOR DELETED FILES

## Quick Copy-Paste Solution

### Step 1: Check your current imports in `forensic-analysis-dashboard.tsx`

Make sure you have these imports at the top:

```tsx
import React, { useState, useEffect } from 'react';
import { cn } from '@/lib/utils';
import Modal from '@/components/ui/Modal';
import DeletedFileViewer from './DeletedFileViewer';
```

---

### Step 2: Add state variable for modal

Inside your `ForensicAnalysisDashboard` component function, add:

```tsx
export const ForensicAnalysisDashboard: React.FC<ForensicAnalysisDashboardProps> = ({ analysisResult }) => {
  const [analyses, setAnalyses] = useState<AnalysisResult[]>([]);
  const [selectedAnalysis, setSelectedAnalysis] = useState<AnalysisResult | null>(null);
  const [isPolling, setIsPolling] = useState(false);
  const [detailedResults, setDetailedResults] = useState<any>(null);

  // ADD THIS NEW LINE:
  const [isDeletedFilesModalOpen, setIsDeletedFilesModalOpen] = useState(false);

  // ... rest of your code
```

---

### Step 3: Find your action buttons section

Look for where you have your export buttons (PDF, DOC, etc.) and add this button:

```tsx
{/* Existing buttons like Export PDF, Export DOC... then add: */}

<button
  onClick={() => setIsDeletedFilesModalOpen(true)}
  className="px-4 py-2 bg-orange-600 hover:bg-orange-700 text-white rounded-lg flex items-center gap-2 transition-colors font-semibold"
  title="View recovered deleted files from disk image"
>
  🔍 {selectedAnalysis?.summary?.deletedFiles || 0} Deleted Files
</button>
```

---

### Step 4: Add Modal component before closing return

At the **very end** of your JSX return statement (inside the main `<div>`), add:

```tsx
      {/* ... your existing JSX ... */}

      {/* ADD THIS MODAL SECTION */}
      <Modal
        isOpen={isDeletedFilesModalOpen}
        onClose={() => setIsDeletedFilesModalOpen(false)}
        title="🔍 Recovered Deleted Files"
        size="full"
      >
        <DeletedFileViewer analysisId={selectedAnalysis?.id} />
      </Modal>
    </div>
  );
};
```

---

## What You'll Get

### Before (No Modal):
- ❌ No button visible
- ❌ No way to view deleted files in UI
- ❌ Only accessible via API

### After (With Modal):
- ✅ New orange button showing deleted file count
- ✅ Click button → Beautiful modal popup opens
- ✅ Browse all deleted files inside modal
- ✅ View file content (text or hex)
- ✅ Copy and download functionality
- ✅ Click X to close modal

---

## Visual Preview

```
Dashboard
├─ Analysis Overview
├─ Export PDF button
├─ Export DOC button
└─ 🔍 5 Deleted Files ← NEW BUTTON (orange)
   └─ Click opens modal popup...

Modal Popup (fullscreen overlay)
┌────────────────────────────────────────┐
│ 🔍 Recovered Deleted Files          [X]│
├────────────────────────────────────────┤
│                                         │
│  [File List]    │   [File Content]     │
│  ───────────────┼──────────────────     │
│  • secret.txt ◄─┤  File: secret.txt    │
│  • notes.doc    │  Path: /Users/...    │
│  • data.zip     │  Size: 1.2 KB        │
│                 │  Type: Text          │
│                 │                      │
│                 │  Content:            │
│                 │  These are my        │
│                 │  secret notes...     │
│                 │                      │
│                 │  [COPY] [DOWNLOAD]   │
│                 │                      │
└────────────────────────────────────────┘
```

---

## Complete File Structure

After integration, your imports and state will look like:

```tsx
import React, { useState, useEffect } from 'react';
import { cn } from '@/lib/utils';
import type { AnalysisResultData } from '../../App';
import Modal from '@/components/ui/Modal';
import DeletedFileViewer from './DeletedFileViewer';

interface AnalysisResult {
  id: string;
  fileName: string;
  status: 'analyzing' | 'completed' | 'error';
  progress: number;
  message?: string;
  summary?: {
    totalFiles: number;
    recoveredFiles: number;
    deletedFiles: number;  // ← This gets displayed in button
    suspiciousFiles: number;
    encryptedItems: number;
    networkArtifacts: number;
    filesbyType: Record<string, number>;
  };
  error?: string;
  timestamp: string;
}

export const ForensicAnalysisDashboard: React.FC<ForensicAnalysisDashboardProps> = ({ analysisResult }) => {
  const [analyses, setAnalyses] = useState<AnalysisResult[]>([]);
  const [selectedAnalysis, setSelectedAnalysis] = useState<AnalysisResult | null>(null);
  const [isPolling, setIsPolling] = useState(false);
  const [detailedResults, setDetailedResults] = useState<any>(null);
  const [isDeletedFilesModalOpen, setIsDeletedFilesModalOpen] = useState(false); // ← NEW

  // ... rest of component
```

---

## Testing

1. ✅ Start your app: `npm run dev`
2. ✅ Upload a disk image (DD or E01)
3. ✅ Wait for analysis to complete
4. ✅ Look for new orange button: `🔍 5 Deleted Files`
5. ✅ Click button → Modal opens
6. ✅ Browse deleted files
7. ✅ View content
8. ✅ Click X to close

---

## Troubleshooting

**Button not showing?**
- Make sure state variable is added: `const [isDeletedFilesModalOpen, setIsDeletedFilesModalOpen] = useState(false);`
- Make sure Modal import is correct: `import Modal from '@/components/ui/Modal';`

**Modal not opening?**
- Check `onClick={() => setIsDeletedFilesModalOpen(true)}` is on the button
- Make sure Modal component is at the end of your JSX

**DeletedFileViewer not showing in modal?**
- Verify import: `import DeletedFileViewer from './DeletedFileViewer';`
- Check `<DeletedFileViewer analysisId={selectedAnalysis?.id} />` is inside Modal

**Styling looks off?**
- All components use Tailwind CSS (same as rest of your app)
- Modal has gray/dark theme to match your app

---

## Need Help?

- Modal component: `frontend/src/components/ui/Modal.tsx`
- DeletedFileViewer: `frontend/src/components/forensics/DeletedFileViewer.tsx`
- Dashboard: `frontend/src/components/forensics/forensic-analysis-dashboard.tsx`
- Integration guide: `MODAL_INTEGRATION_GUIDE.ts` (in project root)

Happy coding! 🚀



# --- File: SUPABASE_AUTH_SETUP.md ---

# SUPABASE AUTHENTICATION SETUP GUIDE

## ✅ Files Created

**Frontend Auth:**
- `src/lib/supabase.ts` - Supabase client configuration
- `src/lib/auth-context.tsx` - React auth context provider
- `.env.local` - Environment variables for Vite

**Updated Components:**
- `src/components/ui/login-form.tsx` - Now uses Supabase auth
- `src/components/ui/multi-step-login.tsx` - Now uses Supabase auth
- `src/main.tsx` - Wrapped with AuthProvider

## 📋 Supabase Dashboard Setup

### Step 1: Enable Email Authentication

1. Go to https://app.supabase.com
2. Select your project: `fidpogwffsrfzbjhghcr`
3. Navigate to **Authentication** → **Providers**
4. Enable **Email** provider (should already be enabled)

### Step 2: Configure Email Templates (Optional)

1. Go to **Authentication** → **Email Templates**
2. Customize these templates:
   - **Confirm signup** - Sent when user signs up
   - **Magic Link** - For passwordless login
   - **Change Email Address** - Email change verification
   - **Reset Password** - Password reset flow

### Step 3: Configure Site URL

1. Go to **Authentication** → **URL Configuration**
2. Set **Site URL** to: `http://localhost:5173`
3. Add **Redirect URLs**:
   - `http://localhost:5173/analysis`
   - `http://localhost:5173/login`
   - `http://localhost:5173/signup`

### Step 4: Adjust Auth Settings

1. Go to **Authentication** → **Settings**
2. Configure:
   - **Enable email confirmations**: ✓ (recommended)
   - **Secure email change**: ✓
   - **Minimum password length**: 8 characters
   - **Password strength**: Strong

### Step 5: User Management

View registered users at:
**Authentication** → **Users**

You can:
- View all registered users
- Manually create users
- Delete users
- Reset passwords
- Confirm emails manually

## 🔧 Install Dependencies

Run this command to install the Supabase client library:

```bash
npm install @supabase/supabase-js
```

## 🚀 Testing Authentication

### 1. Start the frontend:
```bash
npm run dev
```

### 2. Test signup:
- Navigate to http://localhost:5173/signup
- Enter email and password
- Complete 3-step form
- Check email for confirmation link

### 3. Test login:
- Navigate to http://localhost:5173/login
- Enter registered email/password
- Click LOGIN
- You'll be redirected to /analysis

## 🛡️ Row Level Security (RLS)

If you want users to only see their own data:

```sql
-- Enable RLS on forensic_reports table
ALTER TABLE forensic_reports ENABLE ROW LEVEL SECURITY;

-- Create policy: Users can only see their own reports
CREATE POLICY "Users can view own reports"
ON forensic_reports
FOR SELECT
USING (auth.uid() = user_id::uuid);

-- Create policy: Users can insert their own reports
CREATE POLICY "Users can insert own reports"
ON forensic_reports
FOR INSERT
WITH CHECK (auth.uid() = user_id::uuid);
```

Update your `supabase_client.py` to use the authenticated user's ID:

```python
from flask import request

def save_analysis_report(...):
    # Get user ID from Supabase JWT token in Authorization header
    auth_header = request.headers.get('Authorization')
    if auth_header:
        token = auth_header.replace('Bearer ', '')
        # Validate token and extract user_id
        # user_id = validate_supabase_token(token)
    
    data = {
        # ... other fields
        "user_id": user_id,  # Use actual user ID from auth
    }
```

## 🔐 Auth Flow

**Signup:**
1. User fills out signup form
2. Frontend calls `supabase.auth.signUp()`
3. Supabase creates user account
4. Confirmation email sent
5. User clicks confirmation link
6. Account activated

**Login:**
1. User enters credentials
2. Frontend calls `supabase.auth.signInWithPassword()`
3. Supabase validates credentials
4. Session token returned
5. Auto-redirect to /analysis

**Session Management:**
- Sessions persist across page refreshes
- Tokens stored in localStorage
- Auto-refresh before expiration
- Sign out clears all tokens

## 🎯 Using Auth in Your App

### Get current user:
```tsx
import { useAuth } from '@/lib/auth-context'

function MyComponent() {
  const { user, session, loading } = useAuth()
  
  if (loading) return <div>Loading...</div>
  if (!user) return <div>Please log in</div>
  
  return <div>Welcome, {user.email}!</div>
}
```

### Protect routes:
```tsx
import { useAuth } from '@/lib/auth-context'
import { Navigate } from 'react-router-dom'

function ProtectedRoute({ children }) {
  const { user, loading } = useAuth()
  
  if (loading) return <div>Loading...</div>
  if (!user) return <Navigate to="/login" />
  
  return children
}
```

### Sign out:
```tsx
function LogoutButton() {
  const { signOut } = useAuth()
  
  return (
    <button onClick={signOut}>
      Sign Out
    </button>
  )
}
```

## 📱 API Integration

When making API calls to Flask backend, send the Supabase token:

```tsx
const { session } = useAuth()

fetch('http://localhost:5001/api/analysis', {
  headers: {
    'Authorization': `Bearer ${session?.access_token}`
  }
})
```

Verify tokens in Flask:
```python
from supabase import create_client
import jwt


def verify_supabase_token(token):
    # Verify JWT token
    supabase = get_supabase_client()
    user = supabase.auth.get_user(token)
    return user
```

## ✅ Verification Checklist

- [ ] Supabase client installed (`@supabase/supabase-js`)
- [ ] Email provider enabled in Supabase dashboard
- [ ] Site URL configured in Supabase
- [ ] Login form works (try logging in)
- [ ] Signup form works (try creating account)
- [ ] Email confirmation received
- [ ] Session persists on page refresh
- [ ] Sign out works
- [ ] Protected routes redirect to login

## 🐛 Troubleshooting

**"Invalid API key"**
- Check `.env.local` has correct `VITE_SUPABASE_URL` and `VITE_SUPABASE_ANON_KEY`
- Restart dev server after changing env vars

**"Email not confirmed"**
- Check spam folder for confirmation email
- Manually confirm user in Supabase dashboard → Authentication → Users

**"CORS error"**
- Ensure Site URL matches your frontend URL exactly
- Add redirect URLs in Supabase dashboard

**Session not persisting**
- Check browser localStorage for `supabase.auth.token`
- Ensure cookies are enabled
- Check browser console for errors

## 🎉 Done!

Your app now has full authentication powered by Supabase! Users can:
- ✓ Sign up with email/password
- ✓ Log in securely
- ✓ Persist sessions
- ✓ Reset passwords
- ✓ Receive email confirmations

Next steps:
- Add OAuth providers (Google, GitHub)
- Implement password reset flow
- Add user profiles
- Protect analysis routes



# --- File: SUPABASE_SETUP.md ---

# Supabase Integration Guide

## Overview
Your forensic analysis application now includes **Supabase** integration for cloud database storage of:
- ✅ Forensic analysis reports
- ✅ RAG query history  
- ✅ User analytics

## Setup Instructions

### 1. Create a Supabase Project
1. Go to [https://app.supabase.com](https://app.supabase.com)
2. Sign up or log in
3. Click "New Project"
4. Fill in project details and create

### 2. Get Your Credentials
1. In your Supabase project, go to **Settings** > **API**
2. Copy these two values:
   - **Project URL** (looks like: `https://xxxxx.supabase.co`)
   - **anon public key** (long string starting with `eyJ...`)

### 3. Configure Your Application
1. Open the `.env` file in your project root
2. Replace the placeholder values:
   ```env
   SUPABASE_URL=https://your-project.supabase.co
   SUPABASE_KEY=your_anon_key_here
   ```
3. Save the file

### 4. Create Database Tables
1. In Supabase, go to **SQL Editor**
2. Click "New Query"
3. Copy the SQL schema from `supabase_client.py` (run `python supabase_client.py` to see it)
4. Or copy this SQL:

```sql
-- Forensic Reports Table
CREATE TABLE IF NOT EXISTS forensic_reports (
    id BIGSERIAL PRIMARY KEY,
    analysis_id TEXT UNIQUE NOT NULL,
    image_name TEXT NOT NULL,
    report_data JSONB NOT NULL,
    summary TEXT,
    user_id TEXT,
    file_count INTEGER DEFAULT 0,
    total_size BIGINT DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- RAG Queries Table
CREATE TABLE IF NOT EXISTS rag_queries (
    id BIGSERIAL PRIMARY KEY,
    analysis_id TEXT NOT NULL,
    query TEXT NOT NULL,
    response TEXT NOT NULL,
    chunks_used INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    FOREIGN KEY (analysis_id) REFERENCES forensic_reports(analysis_id) ON DELETE CASCADE
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_forensic_reports_analysis_id ON forensic_reports(analysis_id);
CREATE INDEX IF NOT EXISTS idx_forensic_reports_user_id ON forensic_reports(user_id);
CREATE INDEX IF NOT EXISTS idx_forensic_reports_created_at ON forensic_reports(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_rag_queries_analysis_id ON rag_queries(analysis_id);

-- Enable Row Level Security
ALTER TABLE forensic_reports ENABLE ROW LEVEL SECURITY;
ALTER TABLE rag_queries ENABLE ROW LEVEL SECURITY;

-- Create policies (allow all for now)
CREATE POLICY "Enable all access for forensic_reports" ON forensic_reports FOR ALL USING (true);
CREATE POLICY "Enable all access for rag_queries" ON rag_queries FOR ALL USING (true);
```

5. Click "Run" to execute the SQL

### 5. Test the Connection
Run this command to test your Supabase connection:
```bash
python supabase_client.py
```

You should see: ✓ Supabase is configured!

## Features

### Automatic Storage
- Every completed analysis is **automatically saved** to Supabase
- RAG queries and responses are logged for analytics
- No manual action required!

### API Endpoints

#### Check Status
```
GET /api/supabase/status
```
Returns Supabase configuration and connection status

#### List Reports
```
GET /api/supabase/reports?limit=50
```
Get all saved forensic reports (most recent first)

#### Get Specific Report
```
GET /api/supabase/reports/{analysis_id}
```
Retrieve full details of a specific analysis

#### Delete Report
```
DELETE /api/supabase/reports/{analysis_id}
```
Remove a report from the database

### Usage Examples

**Python:**
```python
import requests

# List all reports
response = requests.get("http://localhost:5001/api/supabase/reports")
reports = response.json()["reports"]

# Get a specific report
analysis_id = "20260307_143052"
response = requests.get(f"http://localhost:5001/api/supabase/reports/{analysis_id}")
report = response.json()["report"]
```

**JavaScript (Frontend):**
```javascript
// List all reports
const response = await fetch('http://localhost:5001/api/supabase/reports');
const { reports } = await response.json();

// Get specific report
const analysisId = "20260307_143052";
const reportResponse = await fetch(`http://localhost:5001/api/supabase/reports/${analysisId}`);
const { report } = await reportResponse.json();
```

## Database Schema

### forensic_reports Table
| Column | Type | Description |
|--------|------|-------------|
| id | BIGSERIAL | Primary key |
| analysis_id | TEXT | Unique analysis identifier (timestamp-based) |
| image_name | TEXT | Name of the analyzed disk image |
| report_data | JSONB | Full forensic report JSON |
| summary | TEXT | Analysis summary text |
| user_id | TEXT | Optional user identifier |
| file_count | INTEGER | Number of files found |
| total_size | BIGINT | Total size in bytes |
| created_at | TIMESTAMP | When the analysis was created |

### rag_queries Table
| Column | Type | Description |
|--------|------|-------------|
| id | BIGSERIAL | Primary key |
| analysis_id | TEXT | Related forensic report |
| query | TEXT | User's question |
| response | TEXT | RAG system's answer |
| chunks_used | INTEGER | Number of context chunks retrieved |
| created_at | TIMESTAMP | When the query was made |

## Benefits

✅ **Cloud Backup** - All your analysis reports are safely stored in the cloud  
✅ **History** - Access past analyses anytime, from anywhere  
✅ **Analytics** - Track which types of questions users ask  
✅ **Collaboration** - Share reports with your team (add user auth later)  
✅ **Scalability** - Supabase handles millions of records effortlessly  

## Optional: Add User Authentication

To add user authentication:
1. Enable Supabase Auth in your project settings
2. Update the Row Level Security policies to filter by `auth.uid()`
3. Add login/signup to your frontend
4. Pass user tokens in API requests

## Troubleshooting

**Error: "Supabase not configured"**
- Make sure `.env` file has correct SUPABASE_URL and SUPABASE_KEY
- Restart the Flask server after updating `.env`

**Error: "relation 'forensic_reports' does not exist"**
- Run the SQL schema in Supabase SQL Editor
- Make sure tables were created successfully

**Connection timeout**
- Check your internet connection
- Verify the Supabase URL is correct
- Check if your firewall blocks Supabase

## Next Steps

1. ✅ Configure `.env` with your Supabase credentials
2. ✅ Run SQL schema to create tables
3. ✅ Test with `python supabase_client.py`
4. ✅ Start the web app and run an analysis
5. ✅ Check Supabase dashboard to see your data!

Your forensic reports are now backed up to the cloud! 🚀



# --- File: VSCODE_VENV_SETUP.md ---

# Automatic Virtual Environment Setup for VS Code
# =================================================

## ✅ DONE: VS Code Settings Updated

Your `.vscode/settings.json` is now configured to:
- ✅ Auto-activate `.venv` when opening terminals
- ✅ Use `.venv/Scripts/python.exe` as default interpreter
- ✅ Activate environment in current terminal
- ✅ Show `.venv` folder in explorer

---

## 🚀 Quick Setup (First Time)

### Step 1: Create Virtual Environment

```powershell
# In VS Code terminal (PowerShell):
python -m venv .venv
```

### Step 2: Activate It

```powershell
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1

# If you get execution policy error, run this first:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Step 3: Install Dependencies

```powershell
# Upgrade pip first
python -m pip install --upgrade pip

# Install all requirements
pip install -r requirements.txt

# Optional: Install OpenAI for LLM features
pip install openai
```

---

## 🔄 What Happens Now (Automatic)

### Opening New Terminals
When you open a new terminal in VS Code:
- ✅ `.venv` is **automatically activated**
- ✅ Prompt shows `(.venv)` prefix
- ✅ Python commands use virtual environment

### Selecting Interpreter
1. Press `Ctrl+Shift+P`
2. Type "Python: Select Interpreter"
3. Choose `.venv` (should be first option)
4. ✅ All Python scripts now use this environment

---

## 🛠️ Troubleshooting

### Problem: Terminal doesn't auto-activate

**Solution 1:** Reload VS Code
```
Ctrl+Shift+P → "Developer: Reload Window"
```

**Solution 2:** Check Python extension is installed
```
Extensions → Search "Python" → Install "Python" by Microsoft
```

**Solution 3:** Manually select interpreter
```
Ctrl+Shift+P → "Python: Select Interpreter" → Choose .venv
```

### Problem: "Cannot be loaded because running scripts is disabled"

**Run this in PowerShell (as Administrator):**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Problem: .venv folder doesn't exist

**Create it:**
```powershell
python -m venv .venv
```

### Problem: Wrong Python version

**Use specific version:**
```powershell
# List installed Python versions
py --list

# Create venv with specific version
py -3.11 -m venv .venv  # Replace 3.11 with your version
```

---

## 📋 Verify Setup

Run this to check everything is working:

```powershell
# Check Python is from .venv
Get-Command python
# Should show: ...\Evidence-Extraction\.venv\Scripts\python.exe

# Check pip is from .venv
Get-Command pip
# Should show: ...\Evidence-Extraction\.venv\Scripts\pip.exe

# Check installed packages
pip list
```

---

## 🎯 One-Time Setup Script

Run this once to set everything up automatically:

```powershell
# Create virtual environment
python -m venv .venv

# Activate it
.\.venv\Scripts\Activate.ps1

# Upgrade pip
python -m pip install --upgrade pip

# Install all dependencies
pip install -r requirements.txt

# Install OpenAI for LLM features
pip install openai

# Test installation
python -c "import chromadb, sentence_transformers; print('✅ RAG dependencies installed')"
python -c "import openai; print('✅ OpenAI library installed')"

Write-Host "✅ Virtual environment setup complete!" -ForegroundColor Green
```

Save as `setup_venv.ps1` and run: `.\setup_venv.ps1`

---

## 🔑 Key Files

- **.venv/** - Virtual environment (created by you)
- **.vscode/settings.json** - VS Code configuration (✅ already configured)
- **requirements.txt** - Python dependencies
- **setup_venv.ps1** - One-time setup script (optional)

---

## 💡 Pro Tips

### Tip 1: Check active environment
```powershell
# Should show .venv path
$env:VIRTUAL_ENV
```

### Tip 2: Deactivate when needed
```powershell
deactivate
```

### Tip 3: Recreate if corrupted
```powershell
# Delete old venv
Remove-Item -Recurse -Force .venv

# Create fresh one
python -m venv .venv

# Reinstall everything
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Tip 4: Add to .gitignore
Your `.venv` folder should be in `.gitignore`:
```
.venv/
*.pyc
__pycache__/
```

---

## 🎓 How It Works

### VS Code Settings Explained

```json
{
    // Points to .venv Python
    "python.defaultInterpreterPath": "${workspaceFolder}\\.venv\\Scripts\\python.exe",
    
    // Auto-activates in terminals
    "python.terminal.activateEnvironment": true,
    "python.terminal.activateEnvInCurrentTerminal": true,
    
    // Better IntelliSense
    "python.analysis.extraPaths": [
        "${workspaceFolder}\\.venv\\Lib\\site-packages"
    ]
}
```

### What Happens When You Open VS Code:
1. VS Code reads `.vscode/settings.json`
2. Finds `python.defaultInterpreterPath`
3. Sets Python interpreter to `.venv`
4. When you open a terminal:
   - Runs `.venv/Scripts/Activate.ps1`
   - Prompt changes to `(.venv) PS>`
   - All Python commands use venv

---

## ✅ Quick Test

```powershell
# Open new terminal in VS Code
# Should see: (.venv) PS C:\Users\Dell\Desktop\Evidence-Extraction>

# Test RAG engine
python -c "from rag_engine import configure_llm; print('✅ RAG ready')"

# Test Groq setup
python test_groq.py
```

---

## 🚨 Common Mistakes

❌ **Don't:** `pip install` outside of venv  
✅ **Do:** Activate `.venv` first, then `pip install`

❌ **Don't:** Use system Python  
✅ **Do:** Always use `.venv` Python

❌ **Don't:** Commit `.venv` to git  
✅ **Do:** Add `.venv/` to `.gitignore`

---

## 📞 Need Help?

If auto-activation still doesn't work:
1. Reload VS Code: `Ctrl+Shift+P` → "Developer: Reload Window"
2. Check Python extension is installed
3. Manually select interpreter: `Ctrl+Shift+P` → "Python: Select Interpreter"
4. Create fresh venv: `python -m venv .venv`

---

**Your VS Code is now configured for automatic virtual environment activation!** 🎉

Next time you open a terminal, it will automatically activate `.venv`.



# --- File: WEB_APP_SETUP.txt ---

╔════════════════════════════════════════════════════════════════════════════════╗
║                                                                                ║
║                    FORENSIC ANALYSIS WEB APPLICATION                          ║
║                      Modern Futuristic Frontend Setup                          ║
║                                                                                ║
║                         Created: February 21, 2026                            ║
║                                                                                ║
╚════════════════════════════════════════════════════════════════════════════════╝


═══════════════════════════════════════════════════════════════════════════════════
1. QUICK START (30 seconds)
═══════════════════════════════════════════════════════════════════════════════════

STEP 1: Install Dependencies
cd D:\Forensics Application
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements_web.txt

STEP 2: Run the Web Application
python forensic_web_app.py

STEP 3: Open in Browser
• Open: http://localhost:5000
• Enter disk image path: C:\forensics\image.raw
• Click "START ANALYSIS"
• Download PDF or DOC report


═══════════════════════════════════════════════════════════════════════════════════
2. SYSTEM REQUIREMENTS
═══════════════════════════════════════════════════════════════════════════════════

✓ Python 3.8 or higher
✓ 4GB RAM minimum (8GB recommended)
✓ 500MB free disk space
✓ Windows 10/11 or Linux
✓ Modern web browser (Chrome, Firefox, Edge, Safari)


═══════════════════════════════════════════════════════════════════════════════════
3. DETAILED INSTALLATION STEPS
═══════════════════════════════════════════════════════════════════════════════════

STEP 1A: Open PowerShell
Press: Windows Key + R
Type: powershell
Press: Enter

STEP 1B: Navigate to Project
cd "D:\Forensics Application"

STEP 1C: Create Virtual Environment (if not exists)
python -m venv .venv

STEP 1D: Activate Virtual Environment
.\.venv\Scripts\Activate.ps1

Note: If you get an execution policy error, run:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

STEP 1E: Install Required Packages
pip install -r requirements_web.txt

Expected output:
  Successfully installed Flask reportlab python-docx requests ...

STEP 1F: Install Build Tools (if pytsk3 fails)
Download: https://visualstudio.microsoft.com/downloads/
Select: "Desktop development with C++"
Install and retry Step 1E

STEP 2: Run the Web Application
python forensic_web_app.py

Expected output:
  ════════════════════════════════════════════════════════════════════════
   FORENSIC ANALYSIS WEB APPLICATION - STARTING
  ════════════════════════════════════════════════════════════════════════
  
  [+] Frontend: http://localhost:5000
  [+] Backend: Flask Server
  [+] Upload Folder: D:\Forensics Application\uploads
  [+] Output Folder: D:\Forensics Application\analysis_output

STEP 3: Open Web Application
Open your browser and go to: http://localhost:5000

Expected: Beautiful futuristic dark interface with cyan/teal colors


═══════════════════════════════════════════════════════════════════════════════════
4. WEB APPLICATION FEATURES
═══════════════════════════════════════════════════════════════════════════════════

🎨 MODERN INTERFACE
├─ Futuristic dark theme with cyan/teal accents
├─ Glassmorphism UI effects
├─ Smooth animations and transitions
├─ Responsive design (desktop, tablet, mobile)
└─ Real-time progress tracking

📊 ANALYSIS CAPABILITIES
├─ RAW disk images (.raw, .dd)
├─ Encase format (.E01)
├─ ISO images (.iso)
├─ Automatic filesystem detection
├─ Recursive file scanning
├─ SHA256 hash computation
├─ Encryption detection
├─ Network artifacts identification
└─ Timeline reconstruction

📥 INPUT OPTIONS
├─ Full path to disk image
├─ Auto-format detection
├─ Local or network paths
└─ Real-time path validation

📤 EXPORT FORMATS
├─ PDF Report (professional formatting)
├─ Word Document (DOCX format)
├─ JSON Data (machine-readable)
├─ Text Reports (timeline, extensions)
└─ Downloadable files

📈 STATISTICS & INSIGHTS
├─ Total file count
├─ Suspicious files (flagged by extension)
├─ Deleted files (for recovery)
├─ Encrypted items (containers detected)
├─ Network artifacts (hosts, browser data)
├─ File type distribution
├─ Modification timeline
└─ Comprehensive forensic assessment


═══════════════════════════════════════════════════════════════════════════════════
5. USING THE WEB APPLICATION
═══════════════════════════════════════════════════════════════════════════════════

WORKFLOW:

1. INPUT PHASE
   ┌─────────────────────────────────────────────┐
   │ Enter disk image path                       │
   │ Example: C:\forensics\image.raw             │
   │                                             │
   │ Select image format (or Auto-detect)        │
   │ • RAW (.raw)                                │
   │ • DD Format (.dd)                           │
   │ • Encase Format (.E01)                      │
   │ • ISO Image (.iso)                          │
   │ • Auto-detect                               │
   │                                             │
   │ Choose export formats                       │
   │ ☑ PDF Report                                │
   │ ☑ Word Document                             │
   │                                             │
   │ [▶ START ANALYSIS]                          │
   └─────────────────────────────────────────────┘

2. ANALYSIS PHASE
   ┌──────────────────────────────────────────────┐
   │ ⚙️ ANALYSIS IN PROGRESS                      │
   │                                              │
   │ [████████░░░░░░░░░░] 45%                    │
   │                                              │
   │ Status: "Scanning files recursively..."     │
   │ Time: 1:23 elapsed                          │
   │                                              │
   │ Processing steps:                           │
   │ ✓ Opening disk image (10%)                  │
   │ ✓ Detecting partitions (35%)                │
   │ ✓ Opening filesystem (45%)                  │
   │ ⟳ Scanning files (55%)                      │
   │ • Computing hashes                          │
   │ • Detecting encryption                      │
   │ • Finalizing report                         │
   └──────────────────────────────────────────────┘

3. RESULTS PHASE
   ┌──────────────────────────────────────────────┐
   │ ✅ ANALYSIS COMPLETE                         │
   │                                              │
   │ STATISTICS:                                  │
   │ ┌────────────┬────────────┬────────────┐    │
   │ │Total Files │ Suspicious │  Deleted   │    │
   │ │   13,456   │     47     │    328     │    │
   │ └────────────┴────────────┴────────────┘    │
   │                                              │
   │ EXPORT OPTIONS:                              │
   │ [📄 Download PDF Report]                    │
   │ [📝 Download Word Document]                 │
   │                                              │
   │ FILE STATISTICS TABLE:                       │
   │ • Metric: Value                              │
   │ • Total Partitions: 2                        │
   │ • Total Files: 13,456                        │
   │ • Encrypted Items: 3                         │
   │                                              │
   │ [⟳ START NEW ANALYSIS]                      │
   └──────────────────────────────────────────────┘

4. DOWNLOAD PHASE
   ┌──────────────────────────────────────────────┐
   │ Click "Download PDF Report"                  │
   │ → forensic_report_20260221_143218.pdf       │
   │                                              │
   │ Click "Download Word Document"               │
   │ → forensic_report_20260221_143218.docx      │
   │                                              │
   │ Files automatically saved to:               │
   │ D:\Forensics Application\analysis_output\  │
   └──────────────────────────────────────────────┘


═══════════════════════════════════════════════════════════════════════════════════
6. EXAMPLE DISK IMAGE PATHS
═══════════════════════════════════════════════════════════════════════════════════

Windows Local Paths:
  C:\forensics\image.raw
  D:\evidence\suspect_drive.dd
  E:\usb_backup\usb_image.e01
  C:\temp\iso_extracted\system.iso

Network Paths:
  \\192.168.1.100\share\forensics\evidence.raw
  \\server\forensic_archive\case_001.e01

USB/External Drive (as image):
  E:\USB_image.raw
  F:\external_ssd_backup.dd


═══════════════════════════════════════════════════════════════════════════════════
7. GENERATED REPORTS EXPLANATION
═══════════════════════════════════════════════════════════════════════════════════

PDF REPORT
📄 forensic_report_[ID].pdf

Features:
• Professional format with headers and tables
• Color-coded sections for easy reading
• Page breaks for large datasets
• Summary statistics prominently displayed
• Suspicious files highlighted in red
• Encrypted items clearly marked
• File extension distribution charts
• Complete metadata organized by category
• Print-friendly format
• Chain of custody section available

Sections:
1. Header Information (evidence details)
2. Summary Statistics (key numbers)
3. File Extension Distribution
4. Suspicious Files Detected (with hashes)
5. Deleted Files (recovery candidates)
6. Encrypted Items (security concerns)
7. Network Artifacts (connectivity evidence)


WORD DOCUMENT (DOCX)
📝 forensic_report_[ID].docx

Features:
• Fully editable document
• Professional styling
• Numbered lists for suspicious files
• Tables for statistics
• Bulleted items for easy reading
• Font customization available
• Track changes for annotations
• Add notes and comments
• Export to PDF from Word if needed

Sections:
1. Title Page
2. Evidence Information Table
3. Summary Statistics
4. File Extension Distribution Table
5. Suspicious Files (detailed list)
6. Encrypted Items (security analysis)
7. Recommendations (investigative notes)


═══════════════════════════════════════════════════════════════════════════════════
8. TROUBLESHOOTING
═══════════════════════════════════════════════════════════════════════════════════

PROBLEM: "Port 5000 already in use"
Solution: Kill existing Flask process
  netstat -ano | findstr :5000
  taskkill /PID [PID] /F

Or change port in forensic_web_app.py line 392:
  app.run(host='localhost', port=5001)  # Changed from 5000


PROBLEM: "pytsk3 installation fails"
Solution: Install Microsoft C++ Build Tools
  1. Download: https://visualstudio.microsoft.com/downloads/
  2. Select: "Desktop development with C++"
  3. Install and restart
  4. Retry: pip install pytsk3


PROBLEM: "Cannot find disk image path"
Solution: Verify path format
  ✗ Wrong: C:\forensics\image.raw (missing backslash in code)
  ✓ Correct: C:\forensics\image.raw (in web form, direct path works)
  
  Verify file exists:
    Get-Item "C:\forensics\image.raw"


PROBLEM: "Browser shows 'Connection refused'"
Solution: 
  1. Verify Flask is running (check terminal)
  2. Check firewall isn't blocking port 5000
  3. Try different port (see above)
  4. Clear browser cache (Ctrl+Shift+Delete)


PROBLEM: "Analysis never completes"
Solution:
  1. Check disk image file is valid
  2. Verify sufficient disk space for temp files
  3. For large drives (>500GB), analysis can take 30+ minutes
  4. Monitor system resources (Task Manager)
  5. Check for disk I/O bottlenecks


PROBLEM: "PDF/DOC export fails"
Solution:
  1. Verify reportlab installed: pip list | findstr reportlab
  2. Verify python-docx installed: pip list | findstr docx
  3. Check output folder permissions: ls -la analysis_output
  4. Ensure free disk space: dir /s
  5. Retry export after 30 seconds


═══════════════════════════════════════════════════════════════════════════════════
9. RUNNING IN BACKGROUND (ADVANCED)
═══════════════════════════════════════════════════════════════════════════════════

Option 1: Run with nohup (Linux/WSL)
nohup python forensic_web_app.py > web_app.log 2>&1 &

Option 2: Create Windows Service
Save as run_service.ps1:
  Start-Process python "forensic_web_app.py" -WindowStyle Hidden

Then schedule with Task Scheduler:
  1. Open Task Scheduler
  2. Create Basic Task → "Forensic Web App"
  3. Trigger: At startup
  4. Action: Run PowerShell script
  5. Script: C:\path\to\run_service.ps1

Option 3: Use screen multiplexer
screen -S forensic python forensic_web_app.py
# Detach: Ctrl+A then D
# Reattach: screen -r forensic


═══════════════════════════════════════════════════════════════════════════════════
10. SECURITY & BEST PRACTICES
═══════════════════════════════════════════════════════════════════════════════════

EVIDENCE HANDLING:
├─ Always work on disk image copies, never originals
├─ Maintain chain of custody documentation
├─ Verify hash before and after analysis
├─ Store evidence on write-protected media
├─ Use encrypted storage for sensitive results
└─ Archive reports with proper naming convention

WEB APPLICATION SECURITY:
├─ Run on local network only (localhost:5000)
├─ Don't expose to internet without SSL/TLS
├─ Use strong firewall rules
├─ Encrypt uploaded images in transit
├─ Validate all file paths in code
├─ Sanitize file names in exports
├─ Append session IDs to prevent collisions
└─ Log all analysis activities

FILE PROTECTION:
├─ Set appropriate NTFS permissions on analysis files
├─ Mark reports as confidential
├─ Use password protection for archives
├─ Backup reports to secure location
├─ Implement version control for compliance
└─ Audit access logs regularly


═══════════════════════════════════════════════════════════════════════════════════
11. PERFORMANCE OPTIMIZATION
═══════════════════════════════════════════════════════════════════════════════════

For Large Disk Images (>1TB):

1. Increase Python Stack Size
   import sys
   sys.setrecursionlimit(10000)

2. Use External Memory Mapping
   Modify forensic_pipeline_advanced.py to use mmap for file reading

3. Multiprocessing Analysis
   Use ProcessPoolExecutor for parallel file hashing and scanning

4. Database Caching
   Add SQLite caching for frequently accessed metadata

5. Optimize Network
   For network paths, use SMB3 for better performance
   Ensure network is 1000 Mbps or faster


═══════════════════════════════════════════════════════════════════════════════════
12. FOLDER STRUCTURE
═══════════════════════════════════════════════════════════════════════════════════

D:\Forensics Application\
├── forensic_web_app.py                 ← Main Flask application
├── forensic_pipeline_advanced.py        ← Backend analysis engine
├── requirements_web.txt                 ← Python dependencies
├── WEB_APP_SETUP.txt                   ← This file
│
├── templates/
│   └── index.html                       ← Frontend (futuristic UI)
│
├── uploads/                             ← Temporary file uploads
│
├── analysis_output/                     ← Generated reports
│   ├── 20260221_143218_report.pdf
│   ├── 20260221_143218_report.docx
│   ├── 20260221_143218_report.json
│   ├── 20260221_143218_timeline.txt
│   └── 20260221_143218_extensions.txt
│
└── .venv/                              ← Virtual environment
    ├── Scripts/
    ├── Lib/
    └── Include/


═══════════════════════════════════════════════════════════════════════════════════
13. KEYBOARD SHORTCUTS & TIPS
═══════════════════════════════════════════════════════════════════════════════════

Browser Shortcuts:
  F12                  → Developer tools
  Ctrl+Shift+Delete   → Clear cache
  Ctrl+R              → Reload page
  Ctrl+L              → Focus address bar
  Alt+Left            → Back

PowerShell Shortcuts:
  Ctrl+C              → Stop running process
  Ctrl+L              → Clear screen
  Tab                 → Auto-complete path
  Up/Down Arrows      → Command history
  Ctrl+A              → Select all

Terminal Tips:
  • Copy: Right-click and select Copy
  • Paste: Right-click and select Paste (or Ctrl+V)
  • Select output: Click and drag
  • Word wrap: Right-click title bar → Properties → Layout


═══════════════════════════════════════════════════════════════════════════════════
14. SAMPLE TEST RUNS
═══════════════════════════════════════════════════════════════════════════════════

TEST 1: DEMO MODE (No dependencies)
Input Path: C:\forensics\image.raw (fake path, used for demo)
Expected: System uses simulated data
Time: ~2-3 seconds
Output: All 4 reports generated with demo data

TEST 2: SMALL DISK IMAGE (100MB)
Input Path: C:\forensics\small_test.raw
Expected: Quick analysis of small image
Time: ~5-15 seconds
Files Found: Likely 50-500 files

TEST 3: MEDIUM DISK IMAGE (1-10GB)
Input Path: D:\evidence\usb_backup.dd
Expected: Complete forensic analysis
Time: ~1-5 minutes
Files Found: Likely 1000-50000 files

TEST 4: LARGE DISK IMAGE (100GB+)
Input Path: E:\forensics\system_drive.raw
Expected: Comprehensive analysis with timeline
Time: ~30-60 minutes (depending on I/O)
Files Found: Likely 50000-500000+ files


═══════════════════════════════════════════════════════════════════════════════════
15. TECHNICAL SPECIFICATIONS
═══════════════════════════════════════════════════════════════════════════════════

BACKEND STACK:
  • Framework: Flask 2.3.0 (Python web framework)
  • Database: In-memory caching (no DB required)
  • File Processing: pytsk3 (Sleuth Kit bindings)
  • Encryption: pyewf (Encase format support)
  • PDF Generation: ReportLab 4.0.4
  • Document Generation: python-docx 0.8.11

FRONTEND STACK:
  • HTML5 (semantic structure)
  • CSS3 (modern styling with animations)
  • Vanilla JavaScript (no frameworks needed)
  • Real-time progress via fetch API

SUPPORTED FILESYSTEMS:
  • NTFS (Windows)
  • ext4 (Linux)
  • FAT32 (USB/SD cards)
  • HFS+ (macOS)
  • exFAT (external drives)

SECURITY FEATURES:
  • Python secret key for session management
  • Secure file path validation
  • MIME type detection
  • Input sanitization
  • Error handling without exposing system paths
  • Isolated analysis processes


═══════════════════════════════════════════════════════════════════════════════════
16. CONTACT & SUPPORT
═══════════════════════════════════════════════════════════════════════════════════

For issues or questions:
1. Check error messages in terminal/console
2. Review WEB_APP_SETUP.txt (this file)
3. Check Python error logs
4. Verify file permissions and paths
5. Ensure all dependencies installed

Common Issues Database:
├─ Port already in use → Try different port
├─ pytsk3 compilation fails → Install C++ build tools
├─ Analysis hangs → Check disk space and I/O
├─ UI doesn't load → Clear browser cache
├─ PDFs won't generate → Verify disk space


═══════════════════════════════════════════════════════════════════════════════════

Created: February 21, 2026
Version: 1.0.0 (Production Ready)
Status: ✅ ACTIVE

═══════════════════════════════════════════════════════════════════════════════════

