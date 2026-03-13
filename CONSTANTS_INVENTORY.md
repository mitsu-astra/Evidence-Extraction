# Constants Inventory & Configuration Reference
> **Purpose:** Centralized documentation of all constants across the codebase  
> **Last Updated:** March 8, 2026  
> **Standard:** Industry best practice for configuration management

---

## 📋 Table of Contents
1. [Backend Python Constants](#backend-python-constants)
2. [Frontend TypeScript Constants](#frontend-typescript-constants)
3. [Environment Variables](#environment-variables)
4. [Consolidation Opportunities](#consolidation-opportunities)
5. [Naming Conventions](#naming-conventions)

---

## 🐍 Backend Python Constants

### 🔧 Core Forensics Module (`backend/core/`)

#### **`constants.py`** *(Centralized - ✅ PREFERRED)*
```python
# File Extension Lists
SUSPICIOUS_EXTENSIONS = ['.exe', '.bat', '.ps1', '.dll', '.scr', '.vbs', '.js', 
                        '.com', '.msi', '.sys', '.pif', '.cmd', '.jar', '.sh']
NETWORK_ARTIFACT_EXTENSIONS = ['.pcap', '.pcapng', '.cap', '.log', '.dat', 
                               '.db', '.sqlite']

# Encryption Detection
ENCRYPTION_SIGNATURES = {
    'truecrypt': b'TRUE',
    'veracrypt': b'VERA', 
    'bitlocker': b'VALID_TABLE',
    'luks': b'LUKS\xba\xbe',
    'pgp': b'\x99'
}

# LLM Configuration
DEFAULT_LLM_ENDPOINT = 'http://localhost:11434'
DEFAULT_LLM_MODEL = 'llama2'
DEFAULT_LLM_TIMEOUT = 2  # seconds (health check)
DEFAULT_LLM_GENERATE_TIMEOUT = 120  # seconds (generation)
```

**Status:** ✅ Active - Primary constants file  
**Used By:** `forensic_pipeline_advanced.py`

---

### 🌐 Web Application (`backend/web/`)

#### **`forensic_web_app.py`**
```python
# Flask Application
app = Flask(__name__)
app.secret_key = 'forensic-analysis-secret-key-2026'

# Directory Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
OUTPUT_FOLDER = os.path.join(BASE_DIR, 'analysis_output')

# File Upload Configuration
ALLOWED_EXTENSIONS = {'raw', 'dd', 'e01', 'img', 'iso', 'bin', 'dmg'}

# Analysis State Management
analysis_status = {
    'current': None,
    'progress': 0,
    'status': 'idle',
    'message': '',
    'errors': [],
    'results': None,
    'rag_collection': None
}

# RAG Module Lazy Loading
_rag_loaded = False
_vectorize_and_store = None
_rag_ask = None
```

**Status:** ✅ Active  
**Consolidation Note:** Consider moving paths to `constants.py`

---

### 🤖 RAG Engine (`backend/rag/`)

#### **`rag_engine.py`**
```python
# Directory Configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHROMA_DIR = os.path.join(BASE_DIR, "chromadb_store")

# Embedding Model
_EMBED_MODEL_NAME = "all-MiniLM-L6-v2"  # 384-dim, local inference

# LLM Configuration
_llm_model = "gpt-4o-mini"  # OpenAI-compatible
_llm_enabled = False

# RAG Search Parameters
DISTANCE_THRESHOLD = 0.75  # cosine distance threshold

# System Prompts
SYSTEM_PROMPT = """..."""  # Multi-line forensic analysis prompt

# Query Processing
_FORENSIC_KEYWORDS = {
    'file': 0.8, 'disk': 0.9, 'evidence': 1.0, 'forensic': 1.0,
    'malware': 0.9, 'hash': 0.8, 'deleted': 0.9, 'timeline': 0.8,
    'extension': 0.7, 'path': 0.7, 'size': 0.6
}

_IRRELEVANT_RESPONSE = "I can only answer questions about the forensic analysis..."

_IRRELEVANT_PATTERNS = {
    'greeting': [r'\bhello\b', r'\bhi\b', r'\bhey\b'],
    'personal': [r'\byour name\b', r'\bwho are you\b'],
    'capabilities': [r'\bwhat can you\b', r'\bhelp me with\b']
}

# Lazy-Load Singletons
_chroma_client = None
_llm_client = None
```

**Status:** ✅ Active  
**Note:** Large module with many internal constants

---

### 🔐 Authentication Services (`backend/services/`)

#### **`supabase_client.py`**
```python
env_path = Path(__file__).parent / '.env'

# Supabase Configuration
SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")
```

#### **`forensic_auth.py`**
```python
env_path = Path(__file__).parent / '.env'

# Supabase Configuration (DUPLICATE)
SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")
```

**Status:** ⚠️ **DUPLICATE** - Both files load same env vars  
**Consolidation:** Should import from `supabase_client.py`

---

## ⚛️ Frontend TypeScript Constants

### 📱 Main Application (`frontend/src/`)

#### **`App.tsx`**
```typescript
// UI Card Styling
const CARD_COLORS = {
  bg:     'rgba(0, 0, 0, 0.4)',
  border: '#4a2020',
  text:   '#ffffff',
}

// Navigation Items
const navItems = [
  { name: 'Home', url: '/', icon: Home },
  { name: 'Upload', url: '/analysis', icon: Upload },
  { name: 'Analysis', url: '/analysis', icon: BarChart3 },
  { name: 'Report', url: '/analysis', icon: FileText },
]
```

**Status:** ✅ Active - Component-local constants

---

### 🎨 UI Components (`frontend/src/components/ui/`)

#### **`ColorPicker.tsx`**
```typescript
const DEFAULTS = {
  // Default values for color picker
  // (values not shown in search results)
}
```

---

### 🔗 Library Utilities (`frontend/src/lib/`)

#### **`supabase.ts`**
```typescript
const supabaseUrl = import.meta.env.VITE_SUPABASE_URL || 
                   'https://fidpogwffsrfzbjhghcr.supabase.co'

const supabaseAnonKey = import.meta.env.VITE_SUPABASE_ANON_KEY || 
                       'eyJhbGc...[truncated]...'

export const supabase = createClient(supabaseUrl, supabaseAnonKey)
```

**Status:** ✅ Active  
**Security Note:** Default keys should be removed in production

---

## 🌍 Environment Variables

### **`.env.example`** *(Configuration Template)*

#### 🤖 LLM / AI Configuration
```bash
GROQ_API_KEY=gsk_your_groq_api_key_here
OPENAI_API_KEY=sk-your-openai-key-here  # Alternative
LLM_MODEL=llama-3.3-70b-versatile
LLM_PROVIDER=groq
```

#### 📧 Email Service (Optional)
```bash
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=your-email@gmail.com
SENDER_PASSWORD=your-gmail-app-password-here
```

#### 🔐 Supabase (Optional)
```bash
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-anon-key
```

#### ⚛️ Frontend Environment Variables
```bash
VITE_SUPABASE_URL=https://your-project.supabase.co
VITE_SUPABASE_ANON_KEY=your-key-here
```

**Location:** Root directory (`.env`, `.env.example`, `.env.local`)  
**Security:** `.env` in `.gitignore` ✅

---

## 🔄 Consolidation Opportunities

### 🔴 **Priority 1: Immediate Duplicates**

#### 1. **Supabase Configuration (High Priority)**
**Problem:** Duplicate Supabase URL/Key loading in 2 files
```
- backend/services/supabase_client.py [Lines 26-27]
- backend/services/forensic_auth.py [Lines 28-29]
```

**Solution:**
```python
# In forensic_auth.py, change from:
SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")

# To:
from supabase_client import SUPABASE_URL, SUPABASE_KEY
```

---

#### 2. **BASE_DIR Pattern (Medium Priority)**
**Problem:** `BASE_DIR` redefined in 3 files with same logic
```
- backend/web/forensic_web_app.py [Line 32]
- backend/rag/rag_engine.py [Line 49]
```

**Solution:** Create shared path utilities
```python
# backend/core/paths.py
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent
BACKEND_ROOT = PROJECT_ROOT / "backend"
WEB_ROOT = BACKEND_ROOT / "web"
RAG_ROOT = BACKEND_ROOT / "rag"
CORE_ROOT = BACKEND_ROOT / "core"
UPLOAD_FOLDER = WEB_ROOT / "uploads"
OUTPUT_FOLDER = WEB_ROOT / "analysis_output"
CHROMA_DIR = PROJECT_ROOT / "chromadb_store"
```

---

### 🟡 **Priority 2: Naming Standardization**

#### Inconsistent Naming Patterns
| Current Name | Module | Suggested Standard |
|--------------|--------|-------------------|
| `_EMBED_MODEL_NAME` | rag_engine.py | `DEFAULT_EMBEDDING_MODEL` |
| `_llm_model` | rag_engine.py | `DEFAULT_LLM_MODEL` |
| `_FORENSIC_KEYWORDS` | rag_engine.py | `FORENSIC_KEYWORD_WEIGHTS` |
| `analysis_status` | forensic_web_app.py | `ANALYSIS_STATUS_TEMPLATE` |

**Rationale:** Follow Python naming conventions
- `UPPER_CASE` for module-level constants
- `_prefixed` only for truly private implementation details

---

### 🟢 **Priority 3: Future Enhancements**

#### 1. **Configuration Class Pattern**
Consider moving from individual constants to configuration classes:

```python
# backend/core/config.py
from dataclasses import dataclass

@dataclass
class ForensicConfig:
    """Centralized forensic analysis configuration."""
    suspicious_extensions: list[str]
    encryption_signatures: dict[str, bytes]
    
@dataclass  
class LLMConfig:
    """LLM service configuration."""
    endpoint: str = "http://localhost:11434"
    model: str = "llama2"
    timeout: int = 2
    generate_timeout: int = 120

@dataclass
class PathConfig:
    """Application path configuration."""
    upload_folder: Path
    output_folder: Path
    chroma_dir: Path
```

**Benefits:**
- Type safety
- Auto-completion
- Validation
- Easy testing with dependency injection

---

## 📐 Naming Conventions

### ✅ **Current Standards (Keep)**

#### Python
```python
# Module-level constants
UPPER_SNAKE_CASE = "value"

# Private module constants
_lower_with_prefix = "internal"

# Configuration dictionaries
config_name = {...}

# Class constants
class MyClass:
    CLASS_CONSTANT = "value"
```

#### TypeScript
```typescript
// Exported constants
export const UPPER_SNAKE_CASE = "value"

// Component-local constants
const UPPER_SNAKE_CASE = "value"

// Config objects
const configName = {...}
```

### 📋 **Recommendations**

1. **Environment Variables:** `UPPER_SNAKE_CASE`
2. **Module Constants:** `UPPER_SNAKE_CASE`
3. **Private Constants:** `_UPPER_SNAKE_CASE` (only if truly internal)
4. **Config Objects:** `lower_snake_case` (Python) or `camelCase` (TS)
5. **Type Hints:** Always include for Python 3.10+

---

## 🔍 Quick Reference: Where to Add New Constants

| Constant Type | Location | Example |
|---------------|----------|---------|
| Forensic file patterns | `backend/core/constants.py` | `SUSPICIOUS_EXTENSIONS` |
| LLM configuration | `backend/core/constants.py` | `DEFAULT_LLM_MODEL` |
| Web app paths | `backend/core/constants.py` | Consider new `paths.py` |
| RAG hyperparameters | `backend/rag/rag_engine.py` | `DISTANCE_THRESHOLD` |
| UI styling constants | Component file | `CARD_COLORS` in `App.tsx` |
| API keys | `.env` file | `GROQ_API_KEY` |
| Default URLs | `.env.example` + fallback | Use `os.getenv()` |

---

## 🚀 Migration Checklist

When consolidating constants, follow these steps:

- [ ] **1. Identify duplicates** (use grep/search)
- [ ] **2. Choose canonical location** (prefer `constants.py`)
- [ ] **3. Update imports** in dependent files
- [ ] **4. Run tests** to verify no breakage
- [ ] **5. Remove old definitions**
- [ ] **6. Update this inventory**
- [ ] **7. Document in commit message**

---

## 📚 Additional Resources

- [Python Constants Best Practices](https://peps.python.org/pep-0008/#constants)
- [TypeScript Const Assertions](https://www.typescriptlang.org/docs/handbook/release-notes/typescript-3-4.html#const-assertions)
- [12-Factor App: Configuration](https://12factor.net/config)
- [Google Style Guide: Constants](https://google.github.io/styleguide/pyguide.html#s3.16-naming)

---

## 🔄 Maintenance Notes

**When to Update This File:**
- Adding new constants to any module
- Consolidating duplicate constants
- Changing constant values that affect multiple modules
- Refactoring configuration structure

**Review Frequency:** Monthly or before major releases

---

**Last Audit:** March 8, 2026  
**Next Audit:** April 8, 2026  
**Maintained By:** Development Team
