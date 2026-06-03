# Testing the Case Workflow

## Overview

This document describes the end-to-end case workflow for the Forensic Analysis Platform — from login to case creation, analysis, RAG chat, and history recovery.

---

## Supported Evidence Formats

- `.raw` — RAW disk image
- `.dd` — DD disk image
- `.e01` — EnCase Evidence File (Expert Witness Format)
- `.img` — Generic disk image
- `.iso` — ISO disk image
- `.bin` — Binary disk image
- `.dmg` — Apple Disk Image

---

## Complete Workflow

### Step 1: Start the Application

```bash
# Option A: One-click start (recommended)
.\START_ALL.bat

# Option B: Manual start
# Terminal 1 - Backend
cd backend/web && python forensic_web_app.py

# Terminal 2 - Frontend
npm run dev
```

### Step 2: Login

1. Open browser to `http://localhost:5173`
2. Click **"LOGIN"** button on hero page
3. Use existing credentials:
   - UID: `FORN000001`, Password: `Test@1234` (test admin)
   - Or signup with a `@kmit.edu.in` email

### Step 3: Create New Case

1. After login, click the **"CREATE NEW CASE"** button on the home page
2. Fill in the mandatory fields:
   - **Case Number** (required) — e.g., `FIR/2026/CYBER/0342`
   - **Investigator Name** (required) — e.g., `SI Ramesh Kumar`
3. Optionally upload a FIR PDF document
4. Click **"NEXT: Upload Evidence"**

### Step 4: Upload Evidence

1. Upload disk image file(s) (any supported format above)
2. Click **"START ANALYSIS"**

### Step 5: Analysis Progress

- Real-time progress bar shows pipeline steps:
  - Opening disk image → Detecting partitions → Opening filesystem → Scanning files → Computing hashes → Generating report
- The pipeline iterates all partitions to find a valid filesystem (NTFS, FAT, etc.)
- Auto-redirects to Case Dashboard when complete

### Step 6: Case Dashboard

Two primary action cards:
- **VIEW ANALYSIS** (red) — Interactive forensic analysis with file stats, timeline, and RAG chat
- **VIEW REPORT** (cyan) — Professional report with export to PDF/DOCX

### Step 7: RAG Chat

- Ask natural language questions about the evidence
- Multi-turn conversations with context retention
- All Q&A pairs are saved to the database for future recovery
- Example questions:
  - "Give me a summary of the report"
  - "List all suspicious files"
  - "Are there any deleted files?"
  - "Show encrypted items"

### Step 8: Case History

1. Navigate to **History** from the home page
2. Browse all past investigations
3. Click **"View Details"** on any case to:
   - Reconstruct the full dashboard with file counts and sizes
   - Load the complete RAG chat transcript
   - Continue asking new questions about old evidence

---

## Application Routes

| Route | Description |
|-------|-------------|
| `/` | Hero landing page |
| `/login` | Login page |
| `/home` | Authenticated home (after login) |
| `/history` | Case history — browse all past investigations |
| `/create-case` | Case creation (FIR upload + Evidence upload) |
| `/case/:caseId/dashboard` | Case results dashboard |
| `/case/:caseId/analysis` | Detailed analysis view + RAG chat |
| `/case/:caseId/report` | Report view & export |

---

## Key API Endpoints

```
POST   /api/supabase/cases                  # Create new case
GET    /api/supabase/cases/<uid>             # List cases for an investigator
GET    /api/supabase/cases/<case_id>/details # Get full case details + chat history
POST   /api/upload                           # Upload disk image
POST   /api/analyze                          # Start analysis
GET    /api/status                            # Get analysis progress
GET    /api/results                           # Get analysis results
POST   /api/rag/chat                         # Query evidence (multi-turn)
GET    /api/rag/status                       # Check RAG readiness
GET    /api/export/<format>                  # Export report (pdf/docx)
```

---

## Notes

- All case workflow routes require authentication
- Case number and investigator name are mandatory fields
- The pipeline runs in **Production Mode** using `pytsk3` and `pyewf`
- Reports include investigator-grade sections: Executive Summary, Methodology, Evidence Integrity
- RAG chat transcripts are persisted in the `rag_queries` Supabase table

---

**Last Updated:** April 23, 2026
