# Automatic Virtual Environment Setup for VS Code
# =================================================

## ✅ DONE: VS Code Settings Updated

Your `.vscode/settings.json` is now configured to:
- ✅ Auto-activate `.venv` when opening terminals
- ✅ Use `.venv/Scripts/python.exe` as default interpreter
- ✅ Activate environment in current terminal
- ✅ Show `.venv` folder in explorer

---

## 🚀 Quick Setup (First Time)

### Step 1: Create Virtual Environment

```powershell
# In VS Code terminal (PowerShell):
python -m venv .venv
```

### Step 2: Activate It

```powershell
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1

# If you get execution policy error, run this first:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Step 3: Install Dependencies

```powershell
# Upgrade pip first
python -m pip install --upgrade pip

# Install all requirements
pip install -r requirements.txt

# Optional: Install OpenAI for LLM features
pip install openai
```

---

## 🔄 What Happens Now (Automatic)

### Opening New Terminals
When you open a new terminal in VS Code:
- ✅ `.venv` is **automatically activated**
- ✅ Prompt shows `(.venv)` prefix
- ✅ Python commands use virtual environment

### Selecting Interpreter
1. Press `Ctrl+Shift+P`
2. Type "Python: Select Interpreter"
3. Choose `.venv` (should be first option)
4. ✅ All Python scripts now use this environment

---

## 🛠️ Troubleshooting

### Problem: Terminal doesn't auto-activate

**Solution 1:** Reload VS Code
```
Ctrl+Shift+P → "Developer: Reload Window"
```

**Solution 2:** Check Python extension is installed
```
Extensions → Search "Python" → Install "Python" by Microsoft
```

**Solution 3:** Manually select interpreter
```
Ctrl+Shift+P → "Python: Select Interpreter" → Choose .venv
```

### Problem: "Cannot be loaded because running scripts is disabled"

**Run this in PowerShell (as Administrator):**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Problem: .venv folder doesn't exist

**Create it:**
```powershell
python -m venv .venv
```

### Problem: Wrong Python version

**Use specific version:**
```powershell
# List installed Python versions
py --list

# Create venv with specific version
py -3.11 -m venv .venv  # Replace 3.11 with your version
```

---

## 📋 Verify Setup

Run this to check everything is working:

```powershell
# Check Python is from .venv
Get-Command python
# Should show: ...\Evidence-Extraction\.venv\Scripts\python.exe

# Check pip is from .venv
Get-Command pip
# Should show: ...\Evidence-Extraction\.venv\Scripts\pip.exe

# Check installed packages
pip list
```

---

## 🎯 One-Time Setup Script

Run this once to set everything up automatically:

```powershell
# Create virtual environment
python -m venv .venv

# Activate it
.\.venv\Scripts\Activate.ps1

# Upgrade pip
python -m pip install --upgrade pip

# Install all dependencies
pip install -r requirements.txt

# Install OpenAI for LLM features
pip install openai

# Test installation
python -c "import chromadb, sentence_transformers; print('✅ RAG dependencies installed')"
python -c "import openai; print('✅ OpenAI library installed')"

Write-Host "✅ Virtual environment setup complete!" -ForegroundColor Green
```

Save as `setup_venv.ps1` and run: `.\setup_venv.ps1`

---

## 🔑 Key Files

- **.venv/** - Virtual environment (created by you)
- **.vscode/settings.json** - VS Code configuration (✅ already configured)
- **requirements.txt** - Python dependencies
- **setup_venv.ps1** - One-time setup script (optional)

---

## 💡 Pro Tips

### Tip 1: Check active environment
```powershell
# Should show .venv path
$env:VIRTUAL_ENV
```

### Tip 2: Deactivate when needed
```powershell
deactivate
```

### Tip 3: Recreate if corrupted
```powershell
# Delete old venv
Remove-Item -Recurse -Force .venv

# Create fresh one
python -m venv .venv

# Reinstall everything
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Tip 4: Add to .gitignore
Your `.venv` folder should be in `.gitignore`:
```
.venv/
*.pyc
__pycache__/
```

---

## 🎓 How It Works

### VS Code Settings Explained

```json
{
    // Points to .venv Python
    "python.defaultInterpreterPath": "${workspaceFolder}\\.venv\\Scripts\\python.exe",
    
    // Auto-activates in terminals
    "python.terminal.activateEnvironment": true,
    "python.terminal.activateEnvInCurrentTerminal": true,
    
    // Better IntelliSense
    "python.analysis.extraPaths": [
        "${workspaceFolder}\\.venv\\Lib\\site-packages"
    ]
}
```

### What Happens When You Open VS Code:
1. VS Code reads `.vscode/settings.json`
2. Finds `python.defaultInterpreterPath`
3. Sets Python interpreter to `.venv`
4. When you open a terminal:
   - Runs `.venv/Scripts/Activate.ps1`
   - Prompt changes to `(.venv) PS>`
   - All Python commands use venv

---

## ✅ Quick Test

```powershell
# Open new terminal in VS Code
# Should see: (.venv) PS C:\Users\Dell\Desktop\Evidence-Extraction>

# Test RAG engine
python -c "from rag_engine import configure_llm; print('✅ RAG ready')"

# Test Groq setup
python test_groq.py
```

---

## 🚨 Common Mistakes

❌ **Don't:** `pip install` outside of venv  
✅ **Do:** Activate `.venv` first, then `pip install`

❌ **Don't:** Use system Python  
✅ **Do:** Always use `.venv` Python

❌ **Don't:** Commit `.venv` to git  
✅ **Do:** Add `.venv/` to `.gitignore`

---

## 📞 Need Help?

If auto-activation still doesn't work:
1. Reload VS Code: `Ctrl+Shift+P` → "Developer: Reload Window"
2. Check Python extension is installed
3. Manually select interpreter: `Ctrl+Shift+P` → "Python: Select Interpreter"
4. Create fresh venv: `python -m venv .venv`

---

**Your VS Code is now configured for automatic virtual environment activation!** 🎉

Next time you open a terminal, it will automatically activate `.venv`.
