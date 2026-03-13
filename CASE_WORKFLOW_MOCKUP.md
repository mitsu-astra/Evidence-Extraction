# 🔬 Forensic Analysis Platform - New Case Workflow Mockup

## Overview
This document outlines the new case-based workflow for the Forensic Analysis Platform.

---

## 📋 Page 1: Home / Landing Page

### Layout
```
╔════════════════════════════════════════════════════════════╗
║                                                            ║
║                    [No Top Navigation]                     ║
║                                                            ║
║              ┌─────────────────────────────┐              ║
║              │    EVIDENCE EXTRACTION      │              ║
║              │                             │              ║
║              │  [ DIGITAL FORENSIC         │              ║
║              │    ANALYSIS SUITE ]         │              ║
║              └─────────────────────────────┘              ║
║                                                            ║
║                   3D Parallax Background                   ║
║                   (Forensic Grid Effect)                   ║
║                                                            ║
║              ┌─────────────────────────────┐              ║
║              │                             │              ║
║              │    🆕 CREATE NEW CASE       │              ║
║              │                             │              ║
║              └─────────────────────────────┘              ║
║                    ^                                       ║
║                    │                                       ║
║            Single Primary Action Button                    ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
```

### Changes
- ❌ **Remove**: All 4 navigation buttons from top (Home, Upload, Analysis, Report)
- ✅ **Add**: Single centered "CREATE NEW CASE" button
- 🎨 **Keep**: 3D parallax background, forensic theme

---

## 📋 Page 2: Case Setup - FIR Upload

### Layout
```
╔════════════════════════════════════════════════════════════╗
║  ← Back to Home                                            ║
║ ─────────────────────────────────────────────────────────  ║
║                                                            ║
║                   CREATE NEW CASE                          ║
║                   Step 1 of 2: Upload FIR                  ║
║                                                            ║
║              ┌─────────────────────────────┐              ║
║              │                             │              ║
║              │    📄 Upload FIR Document   │              ║
║              │                             │              ║
║              │   Drag & Drop or Click      │              ║
║              │                             │              ║
║              │   Supported: PDF, DOCX      │              ║
║              │                             │              ║
║              └─────────────────────────────┘              ║
║                                                            ║
║              ┌─────────────────────────────┐              ║
║              │  Case Details (Optional)    │              ║
║              │                             │              ║
║              │  Case Number: ____________  │              ║
║              │  Investigator: __________   │              ║
║              │  Date: __________________   │              ║
║              └─────────────────────────────┘              ║
║                                                            ║
║                        [NEXT →]                            ║
║                    (disabled until file uploaded)          ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
```

### Features
- **FIR Upload**: Accept PDF/DOCX files
- **Drag & Drop**: Visual upload zone
- **Validation**: Check file type before proceeding
- **Optional Fields**: Case metadata (case number, investigator, date)
- **Progress**: Shows "Step 1 of 2"

---

## 📋 Page 3: Case Setup - Evidence Upload

### Layout
```
╔════════════════════════════════════════════════════════════╗
║  ← Back to FIR Upload                                      ║
║ ─────────────────────────────────────────────────────────  ║
║                                                            ║
║                   CREATE NEW CASE                          ║
║                   Step 2 of 2: Upload Evidence             ║
║                                                            ║
║              ┌─────────────────────────────┐              ║
║              │                             │              ║
║              │  💾 Upload Disk Images      │              ║
║              │                             │              ║
║              │   Drag & Drop or Click      │              ║
║              │   (Multiple files allowed)  │              ║
║              │                             │              ║
║              │  RAW · DD · E01 · IMG       │              ║
║              │  ISO · BIN · DMG            │              ║
║              │                             │              ║
║              └─────────────────────────────┘              ║
║                                                            ║
║              ┌─────────────────────────────┐              ║
║              │  Uploaded Files:            │              ║
║              │  ✓ evidence_001.e01  (2.3GB)│              ║
║              │  ✓ evidence_002.raw  (1.8GB)│              ║
║              │  ⏳ evidence_003.dd   (45%)  │              ║
║              └─────────────────────────────┘              ║
║                                                            ║
║                  [START ANALYSIS]                          ║
║              (enabled after at least 1 file)               ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
```

### Features
- **Multiple Files**: Users can upload one or many disk images
- **Upload Progress**: Show individual file upload progress
- **File List**: Display all uploaded files with size
- **Validation**: Check file formats (RAW, DD, E01, IMG, ISO, BIN, DMG)
- **Remove Option**: Allow removing files before analysis

---

## 📋 Page 4: Analysis Progress

### Layout
```
╔════════════════════════════════════════════════════════════╗
║                                                            ║
║                   ANALYZING EVIDENCE                       ║
║                                                            ║
║              ┌─────────────────────────────┐              ║
║              │  Case: CASE-2026-001        │              ║
║              │  FIR: complaint_023.pdf     │              ║
║              │                             │              ║
║              │  Processing 3 Evidence Files│              ║
║              └─────────────────────────────┘              ║
║                                                            ║
║              ┌─────────────────────────────┐              ║
║              │  ████████████░░░░░░ 65%     │              ║
║              │                             │              ║
║              │  ✓ Scanning files...        │              ║
║              │  ⏳ Computing hashes...      │              ║
║              │  ⏸ Timeline generation...   │              ║
║              │  ⏸ Generating report...     │              ║
║              └─────────────────────────────┘              ║
║                                                            ║
║              [ DO NOT CLOSE THIS WINDOW ]                  ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
```

### Features
- **Real-time Progress**: Show progress bar
- **Step-by-step Updates**: Display current operation
- **Case Info**: Show case details and file count
- **Auto-redirect**: Navigate to results page when complete

---

## 📋 Page 5: Case Results Dashboard

### Layout
```
╔════════════════════════════════════════════════════════════╗
║  ← Back to Home                     [Export ▾] [Share ▾]   ║
║ ─────────────────────────────────────────────────────────  ║
║                                                            ║
║                CASE: CASE-2026-001                         ║
║           Analysis Complete ✓ | 2026-03-09 14:32          ║
║                                                            ║
║  ┌────────────────────────────────────────────────────┐   ║
║  │  FIR Document: complaint_023.pdf                   │   ║
║  │  Evidence Files: 3 disk images (5.1 GB total)     │   ║
║  │  Files Recovered: 1,247 files | Total Size: 2.8GB │   ║
║  └────────────────────────────────────────────────────┘   ║
║                                                            ║
║  ┌──────────────────────┐  ┌──────────────────────┐      ║
║  │                      │  │                      │      ║
║  │  📊 VIEW ANALYSIS    │  │  📄 VIEW REPORT      │      ║
║  │                      │  │                      │      ║
║  │  Detailed forensic   │  │  Formal report with  │      ║
║  │  analysis with:      │  │  findings:           │      ║
║  │                      │  │                      │      ║
║  │  • File timeline     │  │  • Executive summary │      ║
║  │  • Hash values       │  │  • File listings     │      ║
║  │  • Metadata          │  │  • Hash verification │      ║
║  │  • File types        │  │  • Chain of custody  │      ║
║  │  • RAG chat          │  │  • Export (PDF/DOCX) │      ║
║  │                      │  │                      │      ║
║  │    [OPEN ANALYSIS]   │  │    [OPEN REPORT]     │      ║
║  │                      │  │                      │      ║
║  └──────────────────────┘  └──────────────────────┘      ║
║                                                            ║
║  Recent Cases:                                             ║
║  • CASE-2026-002 | 2026-03-08 | 4 files                   ║
║  • CASE-2026-001 | 2026-03-07 | 2 files                   ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
```

### Features
- **Two Primary Actions**:
  1. **VIEW ANALYSIS**: Interactive analysis dashboard with charts, timeline, file explorer, RAG chat
  2. **VIEW REPORT**: Formal report view with export options (PDF/DOCX)
  
- **Case Overview**: Summary card with key metrics
- **FIR Reference**: Link to uploaded FIR document
- **Recent Cases**: List of previous cases for quick access
- **Export Options**: Download report in various formats
- **Share**: Share case with team members (if enabled)

---

## 📋 Page 6A: Analysis View (Interactive)

### Layout
```
╔════════════════════════════════════════════════════════════╗
║  ← Back to Case Dashboard         CASE-2026-001            ║
║ ─────────────────────────────────────────────────────────  ║
║  [Timeline] [Files] [Hashes] [Types] [RAG Chat]            ║
║ ─────────────────────────────────────────────────────────  ║
║                                                            ║
║  📊 TIMELINE VIEW                                          ║
║  ┌────────────────────────────────────────────────────┐   ║
║  │  2026-01-15  |  photo001.jpg created               │   ║
║  │  2026-01-16  |  document.docx modified             │   ║
║  │  2026-02-01  |  suspicious.exe accessed            │   ║
║  │  2026-02-03  |  data.zip deleted                   │   ║
║  └────────────────────────────────────────────────────┘   ║
║                                                            ║
║  🔍 AI ASSISTANT (RAG Chat)                                ║
║  ┌────────────────────────────────────────────────────┐   ║
║  │  You: "Show me all deleted files"                  │   ║
║  │  AI: Found 23 deleted files. Here are the details: │   ║
║  │      • data.zip (45 MB) - Deleted 2026-02-03       │   ║
║  │      • temp.txt (2 KB) - Deleted 2026-02-05        │   ║
║  └────────────────────────────────────────────────────┘   ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
```

### Features
- **Tabs**: Timeline, Files, Hashes, Types, RAG Chat
- **Interactive Charts**: Click to filter/drill down
- **RAG Chatbot**: Ask questions about the evidence
- **Search & Filter**: Find specific files or patterns
- **Export Selection**: Export filtered data

---

## 📋 Page 6B: Report View (Formal)

### Layout
```
╔════════════════════════════════════════════════════════════╗
║  ← Back to Case Dashboard         CASE-2026-001            ║
║ ─────────────────────────────────────────────────────────  ║
║  [Export PDF] [Export DOCX] [Print]                        ║
║ ─────────────────────────────────────────────────────────  ║
║                                                            ║
║              FORENSIC ANALYSIS REPORT                      ║
║                                                            ║
║  Case Number: CASE-2026-001                                ║
║  FIR Reference: complaint_023.pdf                          ║
║  Date: March 9, 2026                                       ║
║  Investigator: Det. John Smith                             ║
║                                                            ║
║  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━    ║
║                                                            ║
║  EXECUTIVE SUMMARY                                         ║
║  Analysis of digital evidence recovered from 3 disk        ║
║  images. Total of 1,247 files recovered with verified     ║
║  hash values. Key findings include...                      ║
║                                                            ║
║  EVIDENCE DETAILS                                          ║
║  • evidence_001.e01 (2.3 GB) - SHA256: abc123...          ║
║  • evidence_002.raw (1.8 GB) - SHA256: def456...          ║
║  • evidence_003.dd  (1.0 GB) - SHA256: ghi789...          ║
║                                                            ║
║  FILE INVENTORY                                            ║
║  Total Files: 1,247                                        ║
║  Documents: 234 | Images: 567 | Videos: 12...             ║
║                                                            ║
║  [Full report continues...]                                ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
```

### Features
- **Formal Layout**: Professional report format
- **FIR Integration**: References uploaded FIR document
- **Hash Verification**: Complete hash listings
- **Chain of Custody**: Evidence handling documentation
- **Export**: PDF, DOCX, Print options
- **Digital Signature**: Option to sign report

---

## 🔄 Workflow Summary

```
┌─────────────────┐
│   LANDING PAGE  │  Remove top nav buttons
│                 │  Single "CREATE NEW CASE" button
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  UPLOAD FIR     │  Step 1: Upload PDF/DOCX FIR document
│  (Step 1/2)     │  Optional case metadata
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│ UPLOAD EVIDENCE │  Step 2: Upload one or many disk images
│  (Step 2/2)     │  RAW, DD, E01, IMG, ISO, BIN, DMG
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  ANALYZING...   │  Real-time progress with steps
│                 │  Auto-redirect when complete
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│ CASE DASHBOARD  │  ┌──────────────┐  ┌──────────────┐
│                 │  │   📊 VIEW     │  │   📄 VIEW     │
│  FIR + Evidence │  │   ANALYSIS   │  │   REPORT     │
│  Summary        │  └──────────────┘  └──────────────┘
└─────────────────┘         │                   │
                            ↓                   ↓
                  ┌─────────────────┐  ┌─────────────────┐
                  │  INTERACTIVE    │  │  FORMAL REPORT  │
                  │  ANALYSIS       │  │  WITH EXPORT    │
                  │  • Timeline     │  │  • PDF/DOCX     │
                  │  • Files        │  │  • Print        │
                  │  • RAG Chat     │  │  • Sign         │
                  └─────────────────┘  └─────────────────┘
```

---

## 🎨 Design Specifications

### Colors
- **Primary**: `#dc2626` (Red/Crimson)
- **Secondary**: `#06b6d4` (Cyan)
- **Background**: `#0a0a0a` (Near Black)
- **Surface**: `#1a1a1a` (Dark Gray)
- **Text**: `#ffffff` (White)
- **Text Secondary**: `#9ca3af` (Light Gray)

### Typography
- **Headings**: Oswald, Bold, Uppercase
- **Body**: Inter, Regular
- **Monospace**: Fira Code (for forensic data)

### Buttons
- **Primary Action**: Red background, white text, hover glow
- **Secondary Action**: Outline style, cyan border
- **Back**: Text link with arrow

### Spacing
- **Page Padding**: 2rem (32px)
- **Card Padding**: 1.5rem (24px)
- **Button Padding**: 0.75rem 2rem

---

## 🚀 Implementation Phases

### Phase 1: Basic Flow (MVP)
- [x] Landing page with "Create New Case" button
- [ ] FIR upload page (step 1)
- [ ] Evidence upload page (step 2)
- [ ] Progress tracking
- [ ] Case dashboard with 2 buttons

### Phase 2: Enhanced Features
- [ ] Multiple evidence file support
- [ ] FIR document viewer
- [ ] Case metadata fields
- [ ] Recent cases list

### Phase 3: Advanced Features
- [ ] Interactive analysis dashboard
- [ ] Formal report generation
- [ ] RAG chat integration
- [ ] Export functionality (PDF/DOCX)
- [ ] Case sharing and collaboration

---

## 📝 Notes

1. **FIR Storage**: Store FIR documents in Supabase storage with case association
2. **Case ID Generation**: Auto-generate case IDs (e.g., CASE-YYYY-NNN)
3. **Multi-file Analysis**: Backend should support analyzing multiple disk images in one case
4. **Database Schema**: Add `cases` table with FIR reference, evidence files array, and analysis results
5. **Permissions**: Only case creator can view/edit their cases (unless shared)

---

## 🔗 API Endpoints Needed

```
POST   /api/cases/create              # Create new case
POST   /api/cases/:id/upload-fir      # Upload FIR document
POST   /api/cases/:id/upload-evidence # Upload disk image(s)
POST   /api/cases/:id/analyze         # Start analysis
GET    /api/cases/:id/status          # Get analysis progress
GET    /api/cases/:id                 # Get case details
GET    /api/cases/:id/analysis        # Get analysis data
GET    /api/cases/:id/report          # Get report data
POST   /api/cases/:id/export          # Export report (PDF/DOCX)
GET    /api/cases                     # List all user's cases
```

---

_This mockup represents the complete redesigned workflow for the Forensic Analysis Platform with case-based evidence management._
