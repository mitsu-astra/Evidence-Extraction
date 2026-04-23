# 🔬 Forensic Analysis Platform — Case Workflow

## Overview
This document describes the implemented case-based workflow for the Forensic Analysis Platform.

**Status:** ✅ **FULLY IMPLEMENTED** (as of April 23, 2026)

---

## 📋 Page Flow

### Page 1: Hero Landing Page (`/`)

- Full-screen dark background with forensic theme
- Single **"LOGIN"** primary action button
- No top navigation bar — clean, minimal design

### Page 2: Login (`/login`)

- UID + Password authentication
- Signup with `@kmit.edu.in` email
- Auto-generated UID and password on signup
- "Find UID" email recovery option

### Page 3: Authenticated Home (`/home`)

- **CREATE NEW CASE** — large primary action button
- **Case History** — link to browse past investigations
- Investigator name displayed from localStorage
- Logout option

### Page 4: Case Setup — FIR Upload (`/create-case`, Step 1/2)

- **Case Number** (mandatory)
- **Investigator Name** (mandatory, persisted to localStorage)
- FIR document upload (PDF/DOCX, optional)
- **"NEXT →"** button (disabled until mandatory fields filled)

### Page 5: Case Setup — Evidence Upload (`/create-case`, Step 2/2)

- Disk image upload (RAW, DD, E01, IMG, ISO, BIN, DMG)
- File type validation before upload
- Upload progress indicator
- **"START ANALYSIS"** button (enabled after at least 1 file uploaded)
- Case record created in Supabase before analysis begins

### Page 6: Analysis Progress

- Real-time progress bar (0–100%)
- Step-by-step status messages:
  - Opening disk image → Detecting partitions → Opening filesystem → Scanning files → Computing hashes → Generating report → Vectorizing for RAG
- Multi-partition iteration (skips non-filesystem partitions automatically)
- Auto-redirect to Case Dashboard on completion

### Page 7: Case Dashboard (`/case/:caseId/dashboard`)

- **Case header** with case number, analysis date, evidence summary
- **File statistics** — total files recovered, total size in GB
- **Two action cards:**
  - 📊 **VIEW ANALYSIS** (red) — Interactive analysis + RAG chat
  - 📄 **VIEW REPORT** (cyan) — Professional report + PDF/DOCX export
- **Export** and **Share** buttons in header
- Data loaded from navigation state OR fetched from Supabase (for history)

### Page 8A: Analysis View (`/case/:caseId/analysis`)

- **Forensic Analysis Dashboard** — file type charts, timeline, metadata
- **RAG Chat Assistant** — multi-turn AI-powered evidence queries
  - Pre-loaded chat history when accessed from Case History
  - Quick prompt chips for common questions
  - Sources accordion for transparency
- Back to Home navigation

### Page 8B: Report View (`/case/:caseId/report`)

- **Professional forensic report** with sections:
  - Executive Summary
  - Evidence Details
  - Key Findings
  - Methodology
  - Evidence Integrity Statement
  - Recommendations
- **Export options:** PDF, DOCX
- Investigator-grade formatting with LLM-powered content or dynamic fallback templates

### Page 9: Case History (`/history`)

- List of all past cases for the logged-in investigator
- Each card shows: case number, case name, creation date
- Search/filter support
- **"View Details"** button on each case:
  - Fetches full report data + RAG chat transcript from Supabase
  - Reconstructs the dashboard with all file statistics
  - Re-initializes the RAG collection context for continued questioning

---

## 🔄 Complete Workflow Diagram

```
┌─────────────────┐
│   LANDING PAGE  │  Hero with LOGIN button
│       (/)       │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│     LOGIN       │  UID + Password
│    (/login)     │  Signup with @kmit.edu.in
└────────┬────────┘
         │
         ↓
┌─────────────────┐     ┌─────────────────┐
│  HOME PAGE      │────→│  CASE HISTORY   │
│   (/home)       │     │   (/history)    │
│                 │     │                 │
│ • CREATE CASE   │     │ • Browse cases  │
│ • View History  │     │ • View Details  │
└────────┬────────┘     └────────┬────────┘
         │                       │
         ↓                       │ (fetches from DB)
┌─────────────────┐              │
│  CASE SETUP     │              │
│  Step 1: FIR    │              │
│  Step 2: Evidence│             │
└────────┬────────┘              │
         │                       │
         ↓                       │
┌─────────────────┐              │
│  ANALYZING...   │              │
│  (progress bar) │              │
└────────┬────────┘              │
         │                       │
         ↓                       ↓
┌─────────────────────────────────────┐
│        CASE DASHBOARD               │
│   (/case/:caseId/dashboard)         │
│                                     │
│  ┌──────────────┐  ┌──────────────┐│
│  │ 📊 VIEW      │  │ 📄 VIEW      ││
│  │ ANALYSIS     │  │ REPORT       ││
│  └──────┬───────┘  └──────┬───────┘│
└─────────┼──────────────────┼────────┘
          │                  │
          ↓                  ↓
┌─────────────────┐  ┌─────────────────┐
│  ANALYSIS VIEW  │  │  REPORT VIEW    │
│  • File stats   │  │  • Executive    │
│  • Charts       │  │    Summary      │
│  • RAG Chat     │  │  • Methodology  │
│  • Timeline     │  │  • PDF/DOCX     │
└─────────────────┘  └─────────────────┘
```

---

## 🎨 Design Specifications

### Colors
- **Primary**: `#dc2626` (Red/Crimson)
- **Secondary**: `#06b6d4` (Cyan)
- **Background**: `#0a0a0a` (Near Black)
- **Surface**: `#1a1a1a` (Dark Gray)
- **Text Primary**: `#ffffff` (White)
- **Text Secondary**: `#9ca3af` (Light Gray)

### Typography
- **Headings**: Oswald, Bold, Uppercase, tracking-wide
- **Body**: Righteous / Inter, Regular
- **Monospace**: System monospace (forensic data)

### Key UI Patterns
- **Primary Button**: Red background, white text, hover glow
- **Secondary Button**: Outline, cyan border
- **Cards**: Dark surface with border, hover glow transitions
- **RAG Chat**: Dark chat bubbles with source accordion

---

## 🔗 Implemented API Endpoints

```
POST   /api/supabase/cases                  ✅ Create new case
GET    /api/supabase/cases/<uid>             ✅ List user's cases
GET    /api/supabase/cases/<case_id>/details ✅ Full case reconstruction
POST   /api/upload                           ✅ Upload disk image
POST   /api/analyze                          ✅ Start analysis
GET    /api/status                            ✅ Analysis progress
GET    /api/results                           ✅ Analysis results
POST   /api/rag/chat                         ✅ Multi-turn RAG queries
GET    /api/rag/status                       ✅ RAG readiness check
GET    /api/export/<format>                  ✅ Export PDF/DOCX
POST   /api/auth/signup                      ✅ User registration
POST   /api/auth/login                       ✅ Login
POST   /api/auth/logout                      ✅ Logout
GET    /api/auth/me                          ✅ Current user
POST   /api/auth/find-uid                    ✅ UID recovery by email
```

---

**Last Updated:** April 23, 2026  
**Status:** All phases implemented and functional
