# API Documentation

Complete REST API documentation for the Forensic Analysis Platform.

## 📋 Contents

- **openapi.yaml** - OpenAPI 3.0 specification with all endpoints, schemas, and examples
- **index.html** - Interactive Swagger UI viewer

## 🚀 Quick Start

### Method 1: Using Local Server (Recommended)

The easiest way to view the interactive API documentation:

1. **Run the launcher script:**
   ```powershell
   .\scripts\view_api_docs.ps1
   ```
   
   This automatically:
   - ✅ Starts a local HTTP server on port 8080
   - ✅ Opens your browser to http://localhost:8080
   - ✅ Serves the Swagger UI with full functionality
   
2. **Stop the server:** Press `Ctrl+C` in the terminal when done

### Method 2: Manual Server Start

If you prefer to start the server manually:

```powershell
# Navigate to the API docs folder
cd docs\api

# Start Python's built-in HTTP server
python -m http.server 8080

# Open browser to: http://localhost:8080
```

### Method 3: Open YAML in VS Code

Open `openapi.yaml` in VS Code with the OpenAPI extension:
1. Install: "OpenAPI (Swagger) Editor" extension
2. Open `openapi.yaml`
3. Press `Shift+Alt+P` → "OpenAPI: Show Preview"

## 📚 API Overview

### Endpoints Summary

| Category | Endpoints | Description |
|----------|-----------|-------------|
| **Analysis** | 5 | Upload, analyze, and manage forensic investigations |
| **RAG** | 3 | AI-powered evidence querying and chatbot |
| **Export** | 1 | Generate PDF/DOCX reports |
| **Supabase** | 4 | Cloud storage and report management |
| **Authentication** | 5 | Forensic custom auth system |
| **System** | 2 | Status monitoring and utilities |

### Key Features

- ✅ **Comprehensive Schemas** - Request/response models for all endpoints
- ✅ **Examples** - Real-world request/response examples
- ✅ **Authentication** - Session-based security documented
- ✅ **Error Codes** - All error responses with examples
- ✅ **Try It Out** - Interactive API testing in Swagger UI

## 🔧 Integration Guide

### Frontend Integration (React/TypeScript)

Generate TypeScript client:
```bash
npm install @openapitools/openapi-generator-cli -g
openapi-generator-cli generate -i docs/api/openapi.yaml -g typescript-axios -o frontend/src/api
```

### Python Integration

Generate Python client:
```bash
pip install openapi-generator-cli
openapi-generator-cli generate -i docs/api/openapi.yaml -g python -o clients/python
```

### Postman Collection

Import `openapi.yaml` into Postman:
1. Open Postman
2. File → Import
3. Select `openapi.yaml`
4. All endpoints will be imported automatically

## 📖 Endpoint Categories

### 1. Analysis Endpoints

```
POST   /api/upload                    Upload forensic disk image
POST   /api/analyze                   Start analysis
GET    /api/analysis/{id}/status      Check progress
GET    /api/results                   Get results
GET    /api/reset                     Reset analysis
```

### 2. RAG Endpoints (AI Chatbot)

```
POST   /api/rag/load-report           Load report for AI queries
POST   /api/rag/chat                  Ask questions about evidence
GET    /api/rag/status                Check RAG readiness
```

### 3. Export Endpoint

```
GET    /api/export/{format}           Generate PDF/DOCX report
```

### 4. Supabase Endpoints (Cloud Storage)

```
GET    /api/supabase/status           Check connection
GET    /api/supabase/reports          List saved reports
GET    /api/supabase/reports/{id}     Get specific report
DELETE /api/supabase/reports/{id}     Delete report
```

### 5. Authentication Endpoints (KMIT)

```
POST   /api/auth/signup               Register with KMIT email
POST   /api/auth/login                Login with UID
POST   /api/auth/verify               Verify password
GET    /api/auth/me                   Get current user
POST   /api/auth/logout               Logout
```

### 6. System Endpoints

```
GET    /api/status                    Get analysis status
GET    /                              Dashboard (HTML)
```

## 🔐 Authentication

The API uses **session-based authentication**:

1. **Sign up:** `POST /api/auth/signup` with KMIT email
   - System auto-generates UID (e.g., "KMIT123456")
   - Returns auto-generated password

2. **Login:** `POST /api/auth/login` with UID
   - Session cookie is set automatically

3. **Access protected endpoints** with session cookie

4. **Logout:** `POST /api/auth/logout`

Example:
```javascript
// Signup
const response = await fetch('http://localhost:5001/api/auth/signup', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ email: 'student@kmit.edu.in' })
});
const { uid, password } = await response.json();

// Login
await fetch('http://localhost:5001/api/auth/login', {
  method: 'POST',
  credentials: 'include', // Important! Saves session cookie
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ uid })
});

// Now all subsequent requests include the session
```

## 🎯 Common Workflows

### Workflow 1: Complete Forensic Analysis

```
1. Upload image:       POST /api/upload (file: evidence.E01)
2. Start analysis:     POST /api/analyze (image_path: "/uploads/...")
3. Check status:       GET  /api/analysis/20260307_143022/status
4. Get results:        GET  /api/results
5. Export report:      GET  /api/export/pdf
```

### Workflow 2: AI-Powered Evidence Query

```
1. Load report:        POST /api/rag/load-report
2. Check readiness:    GET  /api/rag/status
3. Ask questions:      POST /api/rag/chat (query: "What suspicious files?")
4. Get AI answer:      (Returns LLM-powered response)
```

### Workflow 3: Cloud Storage

```
1. Complete analysis:  (Follow Workflow 1)
2. Save to cloud:      (Automatic if Supabase configured)
3. List reports:       GET  /api/supabase/reports
4. Retrieve later:     GET  /api/supabase/reports/20260307_143022
5. Delete old:         DELETE /api/supabase/reports/old_id
```

## 📝 Request/Response Examples

### Example 1: Upload Image

**Request:**
```http
POST /api/upload HTTP/1.1
Content-Type: multipart/form-data

--boundary
Content-Disposition: form-data; name="file"; filename="evidence.E01"

[binary data]
--boundary--
```

**Response (200 OK):**
```json
{
  "success": true,
  "message": "File uploaded successfully",
  "filename": "20260307_143022_evidence.E01",
  "filepath": "/uploads/20260307_143022_evidence.E01"
}
```

### Example 2: RAG Chat Query

**Request:**
```http
POST /api/rag/chat HTTP/1.1
Content-Type: application/json

{
  "query": "What suspicious files were found?",
  "top_k": 5,
  "use_llm": true
}
```

**Response (200 OK):**
```json
{
  "success": true,
  "answer": "The analysis found 3 suspicious files: malware.exe (flagged as potential malware), encrypted.dat (encrypted file), and deleted_evidence.doc (recently deleted).",
  "context": [
    {
      "text": "File: malware.exe, Size: 2048KB, Flagged: Suspicious executable",
      "distance": 0.23,
      "metadata": { "file_type": "executable" }
    }
  ],
  "collection": "forensic_20260307_143022",
  "rejected": false
}
```

## 🛠️ Development

### Testing the API

**Using curl:**
```bash
# Test status endpoint
curl http://localhost:5001/api/status

# Upload file
curl -X POST http://localhost:5001/api/upload \
  -F "file=@evidence.E01"

# RAG query
curl -X POST http://localhost:5001/api/rag/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "What files were deleted?"}'
```

**Using Python:**
```python
import requests

# Upload and analyze
files = {'file': open('evidence.E01', 'rb')}
r1 = requests.post('http://localhost:5001/api/upload', files=files)
print(r1.json())

filepath = r1.json()['filepath']
r2 = requests.post('http://localhost:5001/api/analyze', 
                   json={'image_path': filepath})
analysis_id = r2.json()['analysis_id']

# Check status
import time
while True:
    r3 = requests.get(f'http://localhost:5001/api/analysis/{analysis_id}/status')
    status = r3.json()
    print(f"Progress: {status['progress']}%")
    if status['status'] == 'completed':
        break
    time.sleep(5)

# Get results
r4 = requests.get('http://localhost:5001/api/results')
print(r4.json())
```

### Validating the OpenAPI Spec

```bash
# Using swagger-cli
npm install -g @apidevtools/swagger-cli
swagger-cli validate docs/api/openapi.yaml

# Using openapi-spec-validator
pip install openapi-spec-validator
openapi-spec-validator docs/api/openapi.yaml
```

## 📦 Client Libraries

Auto-generate client libraries for any language:

| Language | Command |
|----------|---------|
| **JavaScript/TypeScript** | `openapi-generator-cli generate -i openapi.yaml -g typescript-axios` |
| **Python** | `openapi-generator-cli generate -i openapi.yaml -g python` |
| **Java** | `openapi-generator-cli generate -i openapi.yaml -g java` |
| **C#** | `openapi-generator-cli generate -i openapi.yaml -g csharp` |
| **Go** | `openapi-generator-cli generate -i openapi.yaml -g go` |
| **PHP** | `openapi-generator-cli generate -i openapi.yaml -g php` |

## 🌐 Resources

- **OpenAPI Specification:** https://swagger.io/specification/
- **Swagger UI:** https://swagger.io/tools/swagger-ui/
- **OpenAPI Generator:** https://openapi-generator.tech/
- **Postman:** https://www.postman.com/

## 🐛 Troubleshooting

### Issue: "Failed to fetch ./openapi.yaml" in browser

**Cause:** Browsers block loading local files via JavaScript due to CORS security policy when using `file://` protocol.

**Solution:** Use the HTTP server method (recommended):
```powershell
.\scripts\view_api_docs.ps1
```

This starts a local server at `http://localhost:8080` which properly serves the files.

### Issue: Port 8080 already in use

**Solution:** Use a different port:
```powershell
cd docs\api
python -m http.server 8081  # Use port 8081 instead
# Then open: http://localhost:8081
```

### Issue: YAML file not loading in Swagger UI

**Solution:** Ensure you're accessing via HTTP server, not `file://` protocol. The URL should start with `http://localhost:8080`, not `file:///`.

### Issue: CORS errors

**Solution:** Ensure Flask CORS is properly configured:
```python
CORS(app, resources={r"/api/*": {"origins": ["http://localhost:5173"]}})
```

### Issue: Authentication not working

**Solution:** Include credentials in fetch:
```javascript
fetch(url, { credentials: 'include' })
```

## 📧 Support

For API questions or issues:
- Check the examples in `openapi.yaml`
- Review the main project [README.md](../../README.md)
- Test endpoints in Swagger UI's "Try it out" feature

---

**Last Updated:** March 2026  
**API Version:** 1.0.0  
**OpenAPI Version:** 3.0.3
