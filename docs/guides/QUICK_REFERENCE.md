# 📋 Quick Reference: Forensic Analysis Platform

**Last Updated:** April 23, 2026  
**Version:** 2.0.0

---

## 🚀 Start the Platform

```bash
# One-click start (Windows)
.\START_ALL.bat

# Or manual start:
# Terminal 1: Backend
cd backend\web && python forensic_web_app.py

# Terminal 2: Frontend
npm run dev
```

**Services:**
| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:5001 |
| Swagger UI | http://localhost:8080 |

---

## 🔑 Test Credentials

| Account | UID | Password |
|---------|-----|----------|
| Test Admin | `FORN000001` | `Test@1234` |
| Test User | `FORN000002` | `Test@5678` |
| Demo | `FORN999999` | `Demo@2024` |

---

## 📚 Documentation Map

| **If you want to...** | **Read this** |
|---|---|
| Set up the database | [../setup/DATABASE_MIGRATION.md](../setup/DATABASE_MIGRATION.md) |
| Understand the full workflow | [../architecture/CASE_WORKFLOW_MOCKUP.md](../architecture/CASE_WORKFLOW_MOCKUP.md) |
| Test the case workflow | [TEST_CASE_WORKFLOW.md](TEST_CASE_WORKFLOW.md) |
| View API docs interactively | [../api/](../api/) (Swagger UI) |
| Use test credentials | [TEST_CREDENTIALS.md](TEST_CREDENTIALS.md) |
| Review security practices | [../SECURITY_GUIDE.md](../SECURITY_GUIDE.md) |
| Get project overview | [../../README.md](../../README.md) |

---

## 🗺️ Application Routes

| Route | Description |
|-------|-------------|
| `/` | Hero landing page |
| `/login` | Login/Signup |
| `/home` | Authenticated home |
| `/history` | Case history (all past investigations) |
| `/create-case` | New case workflow (FIR + Evidence) |
| `/case/:id/dashboard` | Case dashboard (file stats, action cards) |
| `/case/:id/analysis` | Analysis view + RAG chat |
| `/case/:id/report` | Report view + PDF/DOCX export |

---

## 🔗 Key API Endpoints

### Analysis
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/upload` | Upload disk image |
| POST | `/api/analyze` | Start forensic analysis |
| GET | `/api/status` | Get analysis progress |
| GET | `/api/results` | Get completed results |
| GET | `/api/reset` | Reset analysis state |

### Case Management
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/supabase/cases` | Create new case |
| GET | `/api/supabase/cases/<uid>` | List user's cases |
| GET | `/api/supabase/cases/<case_id>/details` | Full case + chat history |

### RAG Chat
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/rag/chat` | Query evidence (multi-turn) |
| GET | `/api/rag/status` | Check RAG readiness |
| POST | `/api/rag/load-report` | Load report for vectorization |

### Reports & Export
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/export/<format>` | Export PDF or DOCX |
| GET | `/api/supabase/reports` | List saved reports |
| GET | `/api/supabase/reports/<id>` | Get specific report |

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/signup` | Register (KMIT email) |
| POST | `/api/auth/login` | Login with UID + password |
| POST | `/api/auth/logout` | Logout |
| GET | `/api/auth/me` | Get current session info |
| POST | `/api/auth/find-uid` | Recover UID by email |

---

## 🏗️ Architecture Summary

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│              │     │              │     │              │
│   React UI   │────→│  Flask API   │────→│  Supabase    │
│  (Vite/TS)   │     │ (Python)     │     │ (PostgreSQL) │
│              │     │              │     │              │
└──────────────┘     └──────┬───────┘     └──────────────┘
                            │
                    ┌───────┴───────┐
                    │               │
              ┌─────┴─────┐  ┌─────┴─────┐
              │  pytsk3   │  │  ChromaDB  │
              │  pyewf    │  │  + Groq    │
              │           │  │  (RAG)     │
              │ Forensics │  │  AI Chat   │
              └───────────┘  └───────────┘
```

### Key Components

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Forensic Engine | pytsk3, pyewf | Disk image analysis |
| RAG Engine | ChromaDB, Groq, sentence-transformers | AI-powered evidence queries |
| Report Generator | reportlab, python-docx | Professional PDF/DOCX reports |
| Database | Supabase PostgreSQL | Cases, reports, chat history |
| Auth | Custom KMIT system | UID-based authentication |

---

## 📊 Database Tables

| Table | Key Columns |
|-------|-------------|
| `forensic_users` | uid, email, full_name, department |
| `forensic_password_logs` | uid, generated_at, used |
| `forensic_cases` | case_id (UUID), case_number, investigator_uid |
| `forensic_reports` | analysis_id, case_id, report_data (JSONB), file_count |
| `rag_queries` | analysis_id, query, response, chunks_used |

---

## ✅ Feature Checklist

### Implemented
- [x] E01/RAW/DD disk image analysis (multi-partition)
- [x] File metadata extraction and suspicious file detection
- [x] 3-layer RAG with multi-turn conversation
- [x] Investigator-grade PDF/DOCX report generation
- [x] Case management with mandatory case numbers
- [x] Full case history with detail recovery
- [x] RAG chat transcript persistence and reload
- [x] KMIT email authentication with auto-generated passwords
- [x] Supabase integration with service role key
- [x] OpenAPI/Swagger documentation
- [x] One-click start script (Windows + macOS)

### Planned
- [ ] Advanced malware classification (ML)
- [ ] Network traffic analysis
- [ ] Memory dump analysis
- [ ] Real-time collaboration between investigators
- [ ] Blockchain chain of custody

---

## ⚡ Performance

| Operation | Speed |
|-----------|-------|
| E01 scan (4,500 files) | ~60 seconds |
| RAG query | <2 seconds |
| Report generation (fallback) | Instant |
| Report generation (LLM) | ~10 seconds |
| Vector search | <100ms |

---

**Last Updated:** April 23, 2026  
**Version:** 2.0.0
