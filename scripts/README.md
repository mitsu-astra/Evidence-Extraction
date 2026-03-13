# Scripts Directory

## 🚀 Main Scripts (Use These)

### START_ALL.bat (⭐ Recommended)
**Location:** Project root  
**Purpose:** One-click launcher for the entire platform  
**Launches:**
- Backend (Flask API on port 5000)
- Frontend (Vite dev server on port 5173)
- Swagger UI (API docs on port 8080)

**Usage:** Just double-click `START_ALL.bat` in the project root

---

### INSTALL.bat
**Purpose:** First-time setup - installs all dependencies  
**Installs:**
- Python virtual environment (.venv)
- Python packages (Flask, ChromaDB, etc.)
- npm packages (React, Vite, etc.)

**Usage:** Run once after cloning the repository

---

## 📁 Utility Scripts

### view_api_docs.ps1
**Purpose:** Standalone Swagger UI server  
**Usage:** For viewing API docs only (without starting backend/frontend)  
**Note:** Integrated into START_ALL.bat

### serve_api_docs.ps1
Similar to view_api_docs.ps1

---

## 🗑️ Legacy/Deprecated Scripts

The following scripts are **no longer needed** (functionality moved to START_ALL.bat):

- `START_WEB_APP.bat` - Old launcher (used WSL)
- `START_WEB_APP.ps1` - PowerShell version (hardcoded paths)
- `setup_venv.ps1` - Manual venv setup (now auto in INSTALL.bat)
- `setup_linux.sh` - WSL setup (no longer using WSL)

**You can safely ignore or delete these files.**

---

## ⚡ Quick Start

```bash
# First time setup
cd scripts
INSTALL.bat

# Start the platform
cd ..
START_ALL.bat
```

That's it! 🎉
