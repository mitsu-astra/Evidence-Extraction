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
├── Dockerfile                  # Reproducible backend image build
├── Makefile                    # Offline test/build entry points
├── package-lock.json            # Locked frontend dependency tree
├── requirements_web.lock        # Locked web/API Python dependency tree
├── .nvmrc / .python-version     # Pinned runtime versions
├── START_ALL.bat               # One-click launcher (Windows)
├── start_mac.sh                # One-click launcher (macOS)
└── .env                        # Environment variables (not committed)
```

---

## 🔁 Reproducible Linux setup

### Prerequisites

- **Python 3.12.8** with `venv` and pip (the version is pinned in
  `.python-version`)
- **Node.js 20.19.1** with npm (the version is pinned in `.nvmrc`)
- **GNU Make**
- **Git**
- **Docker 24+** only when using the container deployment path

The commands below install dependencies inside this checkout only. They do not
require a global npm or Python package install.

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd Evidence-Extraction
   ```

2. **Select the pinned runtimes**

   With `pyenv` and `nvm` (recommended):

   ```bash
   pyenv install 3.12.8       # once, if not already installed
   pyenv local 3.12.8
   nvm install 20.19.1        # once, if not already installed
   nvm use 20.19.1
   ```

   Verify them before continuing:

   ```bash
   python --version           # Python 3.12.8
   node --version             # v20.19.1
   npm --version
   ```

   If a version manager is not used, install these exact versions with the
   Linux distribution's local toolchain and run the same verification.

3. **Create the project-local Python environment and install the web stack**

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   python -m pip install --upgrade pip
   python -m pip install --requirement requirements_web.lock
   ```

   `requirements_web.lock` is resolved from the direct web/API requirements in
   `requirements_web.txt` for Python 3.12 and pins their transitive
   dependencies as well. The Docker image installs this lock directly. The
   larger `requirements.txt` additionally installs the RAG, embedding, and
   forensic native-library stack:

   ```bash
   python -m pip install --requirement requirements.txt
   ```

   Install that second file only when those optional capabilities are needed;
   `pytsk3`, `libewf-python`, PyTorch, and the embedding model may require
   platform-specific wheels, native build tools, or a first-run model download.

4. **Install the locked frontend dependency tree**

   ```bash
   npm ci
   ```

   `npm ci` uses the committed `package-lock.json`; do not replace it with
   `npm install` when rebuilding. The optional `requirements.txt` path uses
   lower-bound requirements and is not part of the locked web/API image.

5. **Configure optional services**

   ```bash
   cp .env.example .env
   # Edit .env only if using Groq, Supabase, SMTP, or production settings.
   ```

   The built-in test accounts and the health endpoint work without those
   services. Keep `.env` local and never commit it.

### Running locally

Start the backend in one terminal:

```bash
source .venv/bin/activate
python -m gunicorn backend.web.forensic_web_app:app \
  --bind 127.0.0.1:5001 --timeout 120
```

Start the Vite frontend in a second terminal:

```bash
npm run dev -- --host 127.0.0.1
```

Open `http://127.0.0.1:5173`. Vite proxies `/api` requests to the backend at
`http://127.0.0.1:5001`. The backend health check is
`http://127.0.0.1:5001/api/health`.

For the existing convenience launchers, use `./start_mac.sh` on macOS or
`START_ALL.bat` on Windows. They are not required for a Linux rebuild.

### Offline test command

After setup, run the one repository test command:

```bash
make test
```

This runs `tests/test_local.py` and the existing `npm run build`. It performs
no package installation, network request, cloud-service call, SMTP delivery,
or model download. The Groq and RAG scripts under `tests/` are interactive
integration checks and are intentionally not part of this offline command.

### Container build and run

The Dockerfile pins Node 20.19.1 and Python 3.12.8, runs `npm ci`, builds the
frontend, installs `requirements_web.lock`, and starts Gunicorn:

```bash
docker build --tag evidence-extraction:local .
docker run --rm --publish 5001:5001 evidence-extraction:local
curl --fail http://127.0.0.1:5001/api/health
```

To provide configured services to the container, pass the local environment
file explicitly:

```bash
docker run --rm --env-file .env --publish 5001:5001 evidence-extraction:local
```

The container is the backend/API service. The frontend artifact is built inside
the image and is available locally at `dist/` after `npm run build`; publish
that directory with the static-hosting service of your choice and set
`VITE_API_BASE_URL` to the deployed backend URL before building it.

### Deployment

For a container registry or Linux VM deployment:

```bash
docker build --tag registry.example.com/evidence-extraction:2.1.0 .
docker push registry.example.com/evidence-extraction:2.1.0
docker pull registry.example.com/evidence-extraction:2.1.0
docker run --detach --name evidence-extraction \
  --env-file .env --publish 5001:5001 \
  registry.example.com/evidence-extraction:2.1.0
curl --fail http://127.0.0.1:5001/api/health
```

For a platform that uses the committed `Procfile`, install the web stack with
`python -m pip install --requirement requirements_web.lock` and use this start
command:

```bash
gunicorn backend.web.forensic_web_app:app --bind 0.0.0.0:${PORT:-5001} --timeout 120
```

Build and deploy the frontend separately with `npm ci && npm run build`, then
configure the frontend's `VITE_API_BASE_URL` to the backend service URL.

---

## 🚀 Quick Start (legacy convenience)

The commands above are the reproducible Linux path. The following existing
launchers remain available for local desktop use.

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
- **Python 3.12.8**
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

### Offline local checks

```bash
make test
```

### External integration checks

These checks require credentials and network access; they are not included in
`make test`:

```bash
python tests/test_groq.py
```

### Test RAG Pipeline
```bash
python tests/test_rag_groq.py
```

The RAG path also requires the larger `requirements.txt` environment and a
locally available embedding model. Supabase persistence, Groq generation, and
SMTP delivery remain external services and cannot be verified by an offline
repository rebuild.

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
