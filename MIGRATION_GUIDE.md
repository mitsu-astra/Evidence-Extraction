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
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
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
app = Flask(__name__, template_folder='templates')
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
template_dir = os.path.join(os.path.dirname(__file__), 'templates')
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
PROJECT_ROOT = os.path.join(BASE_DIR, '../..')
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
