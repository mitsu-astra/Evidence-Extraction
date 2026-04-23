# API Documentation

Complete REST API documentation for the Forensic Analysis Platform.

## 📋 Contents

- **openapi.yaml** — OpenAPI 3.0.3 specification with all endpoints, schemas, and examples
- **index.html** — Interactive Swagger UI viewer

## 🚀 Quick Start

### Method 1: One-Click Start (Recommended)

The `START_ALL.bat` launcher automatically starts a Swagger UI server on port 8080:

```bash
.\START_ALL.bat
# Then open: http://localhost:8080
```

### Method 2: Manual Server Start

```powershell
cd docs\api
python -m http.server 8080
# Open browser to: http://localhost:8080
```

### Method 3: VS Code Preview

1. Install: "OpenAPI (Swagger) Editor" extension
2. Open `openapi.yaml`
3. Press `Shift+Alt+P` → "OpenAPI: Show Preview"

---

## 📚 API Overview (v2.0.0)

### Endpoints Summary

| Category | Endpoints | Description |
|----------|-----------|-------------|
| **Analysis** | 5 | Upload, analyze, and manage forensic investigations |
| **Cases** | 3 | Create cases, list history, get full case details |
| **RAG** | 3 | Multi-turn AI chatbot for evidence queries |
| **Export** | 1 | Generate professional PDF/DOCX reports |
| **Supabase** | 4 | Cloud storage and report management |
| **Authentication** | 7 | KMIT auth: signup, login, logout, verify, find-uid |
| **System** | 2 | Status monitoring and utilities |

### Key Features

- ✅ **25+ Endpoints** — Comprehensive forensic platform API
- ✅ **Case Management** — Create, list, and recover full case details
- ✅ **Multi-Turn RAG** — Conversational AI with chat_id session tracking
- ✅ **Chat History Recovery** — Past RAG transcripts loaded from database
- ✅ **Professional Reports** — Investigator-grade PDF/DOCX with executive summaries
- ✅ **Full Schemas** — Request/response models for all endpoints
- ✅ **Examples** — Real-world request/response examples
- ✅ **Try It Out** — Interactive API testing in Swagger UI

---

## 📖 Endpoint Categories

### 1. Analysis Endpoints

```
POST   /api/upload                    Upload forensic disk image
POST   /api/analyze                   Start analysis (async)
GET    /api/analysis/{id}/status      Check progress
GET    /api/results                   Get completed results
GET    /api/reset                     Reset analysis state
```

### 2. Case Management Endpoints

```
POST   /api/supabase/cases                  Create new case
GET    /api/supabase/cases/<uid>             List cases for a user
GET    /api/supabase/cases/<case_id>/details Get full case + chat history
```

### 3. RAG Endpoints (AI Chatbot)

```
POST   /api/rag/load-report           Load report for vectorization
POST   /api/rag/chat                  Multi-turn evidence queries
GET    /api/rag/status                Check RAG readiness
```

### 4. Export Endpoint

```
GET    /api/export/{format}           Generate professional PDF/DOCX
```

### 5. Supabase Storage Endpoints

```
GET    /api/supabase/status           Check Supabase connection
GET    /api/supabase/reports          List saved reports
GET    /api/supabase/reports/{id}     Get specific report
DELETE /api/supabase/reports/{id}     Delete report
```

### 6. Authentication Endpoints

```
POST   /api/auth/signup               Register with KMIT email
POST   /api/auth/login                Login with UID + password
POST   /api/auth/verify               Verify password
GET    /api/auth/me                   Get current user session
GET    /api/auth/user/<uid>           Get user by UID
POST   /api/auth/find-uid             Recover UID by email
POST   /api/auth/logout               Logout
```

### 7. System Endpoints

```
GET    /api/status                    Get analysis status
GET    /                              Root endpoint
```

---

## 🎯 Common Workflows

### Workflow 1: Full Forensic Analysis

```
1. POST   /api/supabase/cases         → Create case record
2. POST   /api/upload                  → Upload disk image
3. POST   /api/analyze                 → Start analysis
4. GET    /api/status                  → Poll until completed
5. POST   /api/rag/chat               → Ask questions
6. GET    /api/export/pdf              → Download report
```

### Workflow 2: Case History Recovery

```
1. GET    /api/supabase/cases/<uid>             → List past cases
2. GET    /api/supabase/cases/<case_id>/details → Get full results + chat
3. POST   /api/rag/chat                         → Continue asking questions
```

### Workflow 3: Multi-Turn RAG Conversation

```
1. POST   /api/rag/chat  → { query: "Summarize the evidence", chat_id: "" }
   Response includes chat_id: "abc-123"
   
2. POST   /api/rag/chat  → { query: "Any deleted files?", chat_id: "abc-123" }
   (Uses conversation context from step 1)
   
3. POST   /api/rag/chat  → { query: "Show me the timeline", chat_id: "abc-123" }
   (Continues the conversation)
```

---

## 🔐 Authentication

The API uses **session-based authentication**:

1. **Sign up:** `POST /api/auth/signup` with `@kmit.edu.in` email
   - Returns auto-generated UID (e.g., `FORN123456`) and password
2. **Login:** `POST /api/auth/login` with UID + password
   - Session cookie is set automatically
3. **Access protected endpoints** with session cookie
4. **Logout:** `POST /api/auth/logout`

### Test Credentials

| Account | UID | Password |
|---------|-----|----------|
| Admin | `FORN000001` | `Test@1234` |
| User | `FORN000002` | `Test@5678` |

---

## 🛠️ Development

### Testing with curl

```bash
# Check status
curl http://localhost:5001/api/status

# Create a case
curl -X POST http://localhost:5001/api/supabase/cases \
  -H "Content-Type: application/json" \
  -d '{"case_number": "CASE-001", "uid": "FORN000001", "case_name": "Test"}'

# Upload and analyze
curl -X POST http://localhost:5001/api/upload -F "file=@evidence.E01"

# RAG query
curl -X POST http://localhost:5001/api/rag/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "What files were deleted?", "use_llm": true}'

# Get case history
curl http://localhost:5001/api/supabase/cases/FORN000001

# Get full case details
curl http://localhost:5001/api/supabase/cases/case-uuid-here/details
```

### Validating the OpenAPI Spec

```bash
npm install -g @apidevtools/swagger-cli
swagger-cli validate docs/api/openapi.yaml
```

---

## 🐛 Troubleshooting

### Issue: YAML file not loading in Swagger UI
**Cause:** Accessing via `file://` protocol  
**Fix:** Use HTTP server: `python -m http.server 8080` in the `docs/api` directory

### Issue: Port 8080 already in use
**Fix:** Use a different port: `python -m http.server 8081`

### Issue: CORS errors when testing
**Fix:** Ensure Flask CORS allows `http://localhost:5173`

---

**Last Updated:** April 23, 2026  
**API Version:** 2.0.0  
**OpenAPI Version:** 3.0.3
