# 🔍 Evidence Extraction & Forensic Analysis Platform

A comprehensive digital forensics platform for analyzing disk images, extracting evidence, and generating AI-powered investigator-grade insights using RAG (Retrieval-Augmented Generation) technology.

## 🎯 Overview

This platform combines traditional forensic analysis with modern AI capabilities to:
- **Extract and analyze** evidence from E01/RAW/DD disk images using `pytsk3` and `pyewf`
- **Index and search** forensic data using ChromaDB vector databases
- **Generate insights** using a 3-layer LLM-powered RAG pipeline (Groq)
- **Produce professional reports** with investigator-grade executive summaries, methodology, and evidence integrity sections
- **Manage cases** with authentication, case history, and persistent RAG chat transcripts
- **Visualize results** through a modern React web interface

---

## 📁 Project Structure

```
Evidence-Extraction/
├── backend/                    # Python backend services
│   ├── core/                  # Forensic pipeline (pytsk3, pyewf)
│   │   ├── forensic_pipeline_advanced.py  # Production pipeline
│   │   ├── forensic_pipeline_demo.py      # Demo mode (no deps)
│   │   └── constants.py                   # Suspicious extensions, etc.
│   ├── rag/                   # RAG engine (ChromaDB, Groq)
│   │   └── rag_engine.py                  # 3-layer LLM RAG
│   ├── services/              # Auth, database, email services
│   │   ├── forensic_auth.py               # KMIT auth system
│   │   └── supabase_client.py             # Database operations
│   └── web/                   # Flask web application
│       └── forensic_web_app.py            # REST API (all routes)
│
├── frontend/                   # React + TypeScript frontend
│   ├── src/
│   │   ├── components/forensics/  # Dashboard, RAG chat, upload UI
│   │   └── pages/                 # CaseHistory, CaseAnalysis, etc.
│   └── index.html
│
├── docs/                       # Documentation
│   ├── api/                   # OpenAPI/Swagger spec + viewer
│   ├── architecture/          # Architecture docs
│   ├── guides/                # User guides
│   └── setup/                 # Setup guides
│
├── config/                     # SQL schemas, configuration
├── analysis_output/            # Generated JSON reports
├── chromadb_store/             # Vector database storage
├── uploads/                    # User uploaded disk images
├── START_ALL.bat               # One-click launcher (Windows)
├── start_mac.sh                # One-click launcher (macOS)
└── .env                        # Environment variables (not committed)
```

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.8+** with pip
- **Node.js 18+** with npm
- **Git** for version control

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Evidence-Extraction
   ```

2. **Backend Setup**
   ```bash
   python -m venv .venv
   
   # Windows:
   .venv\Scripts\activate
   # Linux/Mac:
   source .venv/bin/activate
   
   pip install -r requirements.txt
   ```

3. **Frontend Setup**
   ```bash
   npm install
   ```

4. **Configure Environment**
   ```bash
   cp .env.example .env
   # Edit .env and add your API keys:
   # - GROQ_API_KEY (get free at console.groq.com)
   # - SUPABASE_URL and SUPABASE_KEY (required for auth & history)
   # - SUPABASE_SERVICE_ROLE_KEY (required for backend DB operations)
   ```

### Running the Application

**Option 1: One-Click Start (Recommended)**
```bash
# Windows
.\START_ALL.bat

# macOS/Linux
./start_mac.sh
```
This starts all three services:
- Backend on `http://localhost:5001`
- Frontend on `http://localhost:5173`
- Swagger UI on `http://localhost:8080`

**Option 2: Manual Start**
```bash
# Terminal 1 - Backend
cd backend/web && python forensic_web_app.py

# Terminal 2 - Frontend
npm run dev
```

---

## 🔧 Core Features

### 1. **Forensic Analysis Pipeline**
- **E01/RAW/DD disk image** processing (pyewf + pytsk3)
- **Multi-partition support** — iterates all partitions to find valid filesystems
- **File metadata extraction** with inode-level scanning
- **Suspicious file detection** (executables, scripts, encrypted files)
- **Deleted file recovery** and enumeration
- **JSON report output** with comprehensive statistics

**Location:** `backend/core/forensic_pipeline_advanced.py`

### 2. **RAG (Retrieval-Augmented Generation) Engine**
- **3-Layer LLM Architecture:**
  - **Layer 1:** Query Rewriting (improves vague queries)
  - **Layer 2:** Reasoning (generates answers from context only)
  - **Layer 3:** Verification (prevents hallucinations)
- **Multi-turn conversations** with session-based chat history (12 messages)
- **Vector database** using ChromaDB with sentence-transformers
- **Cloud LLM:** Groq (primary, FREE tier available)
- **Persistent transcripts** — all Q&A saved to Supabase `rag_queries` table

**Location:** `backend/rag/rag_engine.py`

### 3. **Professional Report Generation**
- **Investigator-grade reports** with executive summaries, methodology, and evidence integrity sections
- **Intelligent LLM fallbacks** — produces high-quality templated reports when LLM is unavailable
- **Contextual analysis** — differentiates system files from suspicious files
- **Export to PDF** (reportlab) and **DOCX** (python-docx)

**Location:** `backend/web/forensic_web_app.py` (report generation functions)

### 4. **Case Management & History**
- **Mandatory case numbering** and investigator name
- **Full case history** — browse past investigations by investigator UID
- **Case detail recovery** — click "View Details" on any past case to reconstruct the full dashboard, analysis, and RAG chat transcript
- **Supabase PostgreSQL** storage with service-role key for RLS bypass

**Location:** `backend/services/supabase_client.py`, `frontend/src/pages/CaseHistoryPage.tsx`

### 5. **Web Application**
- **Flask backend** with 25+ REST API endpoints
- **React frontend** with TypeScript
- **Modern dark UI** with Oswald/Righteous typography
- **Real-time analysis** progress with auto-redirect

**Location:** `backend/web/forensic_web_app.py`, `frontend/`

### 6. **Authentication**
- **KMIT email-based** signup with auto-generated UID and password
- **Session-based** authentication with Flask sessions
- **Test credentials** available (see `docs/guides/TEST_CREDENTIALS.md`)

**Location:** `backend/services/forensic_auth.py`

---

## 📊 Technology Stack

### Backend
- **Python 3.8+**
- **pytsk3** — Forensic disk analysis
- **pyewf** — E01 image support
- **Flask** — Web framework + REST API
- **ChromaDB** — Vector database for RAG
- **sentence-transformers** — Text embeddings (all-MiniLM-L6-v2)
- **reportlab** — PDF report generation
- **python-docx** — DOCX report generation

### Frontend
- **React 18** with TypeScript
- **Vite** — Build tool
- **Tailwind CSS** — Styling
- **Lucide React** — Icons
- **React Router** — Navigation

### AI/ML
- **Groq** — FREE cloud LLM (primary)
- **all-MiniLM-L6-v2** — Sentence embeddings
- **3-Layer RAG** — Query rewrite → Reasoning → Verification

### Storage
- **ChromaDB** — Vector database (local)
- **Supabase** — PostgreSQL + Auth (required for cases & history)
- **Local filesystem** — Analysis output, uploads

---

## 🗺️ Application Routes

| Route | Description |
|-------|-------------|
| `/` | Hero landing page |
| `/login` | Login page |
| `/home` | Authenticated home (after login) |
| `/history` | Case history — browse all past investigations |
| `/create-case` | Case creation workflow (FIR + Evidence upload) |
| `/case/:caseId/dashboard` | Case results dashboard |
| `/case/:caseId/analysis` | Detailed analysis view + RAG chat |
| `/case/:caseId/report` | Report view & export |

---

## 📖 Documentation

- **[API Documentation](docs/api/)** — Complete REST API reference (OpenAPI/Swagger)
- **[Database Migration](docs/setup/DATABASE_MIGRATION.md)** — Supabase schema setup
- **[Test Credentials](docs/guides/TEST_CREDENTIALS.md)** — Permanent test accounts
- **[Security Guide](docs/SECURITY_GUIDE.md)** — Best practices and secrets management
- **[Architecture Docs](docs/architecture/)** — System design documents

---

## 🔐 Security & Privacy

- **Local processing** — All forensic analysis runs locally
- **No data sharing** — Evidence never leaves your machine
- **Cloud LLM** — Only redacted queries sent to Groq
- **Row-level security** — Supabase RLS with service-role key for backend
- **Environment variables** — API keys stored securely in `.env`

---

## 🧪 Testing

### Test Groq API Connection
```bash
python tests/test_groq_simple.py
```

### Test RAG Pipeline
```bash
python tests/test_rag_groq.py
```

---

## ⚡ Performance

- **E01 Processing:** ~4,500 files scanned in under 60 seconds
- **RAG Query:** <2 seconds response time
- **LLM Generation:** 500-800 tokens/second (Groq)
- **Vector Search:** <100ms for 10K documents
- **Report Generation:** Instant with fallback templates, ~10s with LLM

---

## 🏆 Credits

Built with:
- pytsk3 by Brian Carrier
- ChromaDB by Chroma
- Groq for blazing-fast LLM inference
- React and the amazing open-source community

---

**Last Updated:** April 23, 2026  
**Version:** 2.0.0

**Made with 🔍 for Digital Forensics**
