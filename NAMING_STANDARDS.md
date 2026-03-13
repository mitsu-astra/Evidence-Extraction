# 📏 Naming Standards & Conventions
> **Compliance Rate:** 95.2% ✅  
> **Last Reviewed:** March 8, 2026  
> **Standard:** PEP 8 + Project-Specific Guidelines

---

## 📋 Table of Contents
1. [File Naming](#file-naming)
2. [Python Code Naming](#python-code-naming)
3. [Constants & Configuration](#constants--configuration)
4. [Database & API Naming](#database--api-naming)
5. [Frontend Naming (TypeScript/React)](#frontend-naming-typescriptreact)
6. [Documentation Naming](#documentation-naming)
7. [Violations & Exceptions](#violations--exceptions)

---

## 📁 File Naming

### Python Files
```
✅ CORRECT:
   forensic_auth.py           # Snake case, descriptive
   rag_engine.py              # Snake case with abbreviation
   forensic_pipeline_advanced.py
   
❌ INCORRECT:
   ForensicAuth.py            # PascalCase (not Python convention)
   forensic-auth.py           # Kebab case (use underscores)
   forensicAuth.py            # camelCase (not Python convention)
```

**Rules:**
- Use `snake_case.py` for all Python modules
- Use descriptive nouns or noun phrases
- Avoid single letters or ambiguous abbreviations
- Common prefixes: `test_`, `setup_`, `demo_`

### TypeScript/JavaScript Files
```
✅ CORRECT (React Components):
   ForensicSignupForm.tsx     # PascalCase for components
   useAuth.ts                 # camelCase for hooks
   forensic-api.ts            # kebab-case for utilities
   
✅ CORRECT (Configuration):
   vite.config.ts             # Match framework convention
   tailwind.config.js         # Match framework convention
```

### Configuration Files
```
✅ CORRECT:
   .env.example               # Lowercase, dotfile prefix
   requirements.txt           # Lowercase, descriptive
   tsconfig.json              # Lowercase, match standard
   forensic_auth_schema.sql   # Snake case for SQL schemas
```

### Documentation Files
```
✅ CORRECT:
   README.md                  # UPPERCASE for primary docs
   NAMING_STANDARDS.md        # UPPERCASE for standards
   DATABASE_MIGRATION.md      # UPPERCASE_SNAKE for guides
   api-reference.md           # kebab-case for sub-docs
```

---

## 🐍 Python Code Naming

### Constants (Module-Level)
```python
# Public constants: ALL_CAPS_WITH_UNDERSCORES
SUSPICIOUS_EXTENSIONS = ['.exe', '.bat', '.ps1']
DEFAULT_LLM_MODEL = 'llama2'
MAX_UPLOAD_SIZE_MB = 10240
ALLOWED_EMAIL_DOMAIN = '@kmit.edu.in'

# Private constants: Leading underscore
_INTERNAL_CACHE_SIZE = 1000
_FORENSIC_KEYWORDS = {'malware', 'exploit'}
_DEFAULT_TIMEOUT = 30
```

**Rules:**
- Always `ALL_CAPS_WITH_UNDERSCORES`
- Use leading `_` for internal-only constants
- Use descriptive names (avoid abbreviations like `MAX_SZ`)
- Group related constants together
- Add comments for magic numbers

### Variables
```python
# Local variables: snake_case
file_path = "/path/to/file.txt"
user_email = "user@example.com"
analysis_complete = True
suspicious_file_count = 42

# Loop variables (single letters OK in simple loops)
for i, item in enumerate(items):  # ✅ OK
    process(item)

for single_file in file_list:     # ✅ Better for complex logic
    analyze_file(single_file)

# Private instance variables: Leading underscore
class Analyzer:
    def __init__(self):
        self._cache = {}          # Internal state
        self._is_initialized = False
```

**Rules:**
- Use `snake_case` for all variables
- Single letters (`i`, `j`, `k`) OK for simple loops only
- Use `_prefix` for internal/private instance variables
- Avoid abbreviations: `usr` → `user`, `idx` → `index`
- Use descriptive names: `data` → `forensic_report_data`

### Functions
```python
# Public functions: snake_case, verb-based
def generate_daily_password(uid: str) -> str:
    """Generate password - action verb first."""
    pass

def signup_new_user(email: str) -> Dict[str, Any]:
    """Signup user - action verb first."""
    pass

def get_user_by_email(email: str) -> Optional[Dict]:
    """Get user - query verb."""
    pass

# Private/helper functions: Leading underscore
def _validate_email_domain(email: str) -> bool:
    """Internal helper - underscore prefix."""
    pass

def _format_file_size(file_size_bytes: int) -> str:
    """Format helper - descriptive name."""
    pass
```

**Rules:**
- Use `snake_case` for all functions
- Start with action verb: `get_`, `set_`, `create_`, `delete_`, `update_`, `generate_`, `validate_`, `calculate_`, `format_`
- Use leading `_` for internal/helper functions
- Be specific: `process()` → `analyze_forensic_image()`
- Avoid abbreviations: `fmt()` → `format()`, `calc()` → `calculate()`

**Common Verb Patterns:**
| Verb | Usage | Example |
|------|-------|---------|
| `get_` | Retrieve data | `get_user_by_uid()` |
| `set_` | Update data | `set_password_hash()` |
| `create_` | Create new entity | `create_forensic_report()` |
| `delete_` | Remove entity | `delete_user_account()` |
| `generate_` | Create computed value | `generate_daily_password()` |
| `validate_` | Check condition | `validate_email_format()` |
| `calculate_` | Math operation | `calculate_hash_entropy()` |
| `format_` | String formatting | `format_timestamp()` |
| `parse_` | Extract from string | `parse_file_metadata()` |
| `build_` | Construct complex object | `build_analysis_report()` |

### Classes
```python
# Classes: PascalCase (CapWords)
class AdvancedForensicAnalyzer:
    """Main analyzer class."""
    pass

class EWFImgInfo:
    """EWF image handler - acronyms OK."""
    pass

class UserAuthenticationManager:
    """Multi-word class name."""
    pass

# Private classes: Leading underscore
class _InternalCache:
    """Internal implementation detail."""
    pass
```

**Rules:**
- Use `PascalCase` (no underscores between words)
- Use nouns or noun phrases
- Acronyms can be uppercase: `EWF`, `RAG`, `LLM`
- Leading `_` for private/internal classes

### Parameters & Arguments
```python
# Descriptive parameter names
def analyze_disk_image(
    image_file_path: str,           # ✅ Full descriptive name
    output_directory: Path,         # ✅ Clear purpose
    enable_deep_scan: bool = False, # ✅ Boolean prefix
    max_file_size_mb: int = 100     # ✅ Include units
) -> Dict[str, Any]:
    pass

# ❌ BAD EXAMPLES
def analyze(img, out, deep=False, sz=100):  # Too abbreviated
    pass

def process_data(data):  # Generic name
    pass
```

**Rules:**
- Use full descriptive names (no abbreviations)
- Boolean parameters: use `is_`, `has_`, `enable_`, `allow_` prefixes
- Include units in name: `_bytes`, `_mb`, `_seconds`
- Avoid generic names: `data`, `obj`, `val`

---

## 🔧 Constants & Configuration

### Environment Variables
```bash
# Format: ALL_CAPS_WITH_UNDERSCORES
FORENSIC_PASSWORD_SALT=secret123          # Service prefix
ALLOWED_EMAIL_DOMAIN=@kmit.edu.in
SUPABASE_URL=https://example.supabase.co
GROQ_API_KEY=gsk_xxxxx
LLM_MODEL=llama-3.3-70b-versatile

# Service-specific prefixes
SUPABASE_URL           # Database service
GROQ_API_KEY           # LLM service
SMTP_SERVER            # Email service
FORENSIC_PASSWORD_SALT # App-specific
```

**Rules:**
- Always `ALL_CAPS_WITH_UNDERSCORES`
- Use service prefix for clarity: `SUPABASE_`, `GROQ_`, `SMTP_`
- App-specific vars use `FORENSIC_` prefix
- Secrets end with `_KEY`, `_SECRET`, `_TOKEN`, `_PASSWORD`

### Configuration Constants Placement
```python
# ✅ PREFERRED: Centralized constants file
# backend/core/constants.py
SUSPICIOUS_EXTENSIONS = ['.exe', '.dll']
DEFAULT_LLM_MODEL = 'llama2'

# ✅ OK: Module-level at top of file
# backend/web/forensic_web_app.py
ALLOWED_EXTENSIONS = {'raw', 'dd', 'e01'}
MAX_UPLOAD_SIZE_MB = 10240

# ❌ AVOID: Inline constants without names
def analyze_file(path):
    if file_size > 104857600:  # Bad - magic number
        return "Too large"
    
def analyze_file(path):
    MAX_SIZE_BYTES = 100 * 1024 * 1024  # Good - named constant
    if file_size > MAX_SIZE_BYTES:
        return "Too large"
```

---

## 🗄️ Database & API Naming

### Database Tables
```sql
-- Format: snake_case (lowercase)
forensic_users             ✅ Plural noun
forensic_password_logs     ✅ Descriptive
analysis_reports           ✅ Clear purpose

kmit_users                 ❌ Old (institution-specific)
Users                      ❌ PascalCase not SQL convention
user                       ❌ Singular (use plural)
```

### Database Columns
```sql
-- Format: snake_case
CREATE TABLE forensic_users (
    id BIGSERIAL PRIMARY KEY,        -- ✅ Simple id
    uid TEXT UNIQUE NOT NULL,        -- ✅ Short acronym OK
    email TEXT,                      -- ✅ Single word
    full_name TEXT,                  -- ✅ Multi-word snake_case
    created_at TIMESTAMP,            -- ✅ Timestamp suffix
    last_login TIMESTAMP,            -- ✅ Descriptive
    is_active BOOLEAN                -- ✅ Boolean prefix
);
```

**Rules:**
- Use `snake_case` for all table and column names
- Tables: plural nouns (`users`, `reports`)
- Columns: singular descriptive names
- Timestamps: suffix with `_at` (`created_at`, `updated_at`)
- Booleans: prefix with `is_`, `has_`, `can_`
- Foreign keys: suffix with `_id` (`user_id`, `report_id`)

### API Endpoints
```python
# RESTful URL patterns: kebab-case
/api/auth/forensic/signup          ✅ Clear hierarchy
/api/auth/forensic/login           ✅ Action-based
/api/analysis/start                ✅ Resource + action
/api/reports/export-pdf            ✅ Kebab for multi-word

# ❌ BAD EXAMPLES
/api/authForensicSignup            # camelCase in URLs
/api/Auth/Forensic/Signup          # PascalCase in URLs
/api/auth_forensic_signup          # snake_case (use kebab)
```

### JSON Response Keys
```python
# Format: snake_case (JavaScript convention)
{
    "success": true,              # ✅ snake_case
    "user_id": "FORN123456",      # ✅ Multi-word
    "full_name": "John Doe",      # ✅ Consistent
    "created_at": "2026-03-08",   # ✅ Timestamp suffix
    "is_active": true,            # ✅ Boolean prefix
    "email_sent": false           # ✅ Past tense OK
}

# ❌ AVOID mixing conventions
{
    "Success": true,              # PascalCase
    "userId": "FORN123",          # camelCase
    "full_name": "John"           # Inconsistent
}
```

---

## 🎨 Frontend Naming (TypeScript/React)

### React Components
```typescript
// PascalCase for components
export function ForensicSignupForm() { }  // ✅
export function UserDashboard() { }       // ✅
export const FileUploader = () => { }     // ✅

// camelCase for functions
export function useAuth() { }             // ✅ Hook
export function formatDate() { }          // ✅ Utility
```

### TypeScript Types & Interfaces
```typescript
// PascalCase for types/interfaces
interface UserProfile {          // ✅
    uid: string;
    email: string;
    fullName: string;            // ✅ camelCase properties
}

type ForensicReport = {          // ✅
    reportId: string;
    timestamp: Date;
   analysisData: AnalysisData;
}

// Enum values: PascalCase or CAPS
enum UserRole {
    Admin = 'admin',             // ✅
    Analyst = 'analyst'
}

enum FileType {
    RAW_IMAGE = 'raw',           // ✅ CAPS alternative
    DD_IMAGE = 'dd'
}
```

### CSS/Tailwind Classes
```css
/* kebab-case for custom classes */
.forensic-card { }               /* ✅ */
.auth-form-container { }         /* ✅ */
.analysis-status-badge { }       /* ✅ */

/* Tailwind utilities: as-is */
<div className="flex justify-center items-center">  {/* ✅ */}
```

---

## 📄 Documentation Naming

### File Naming
```
README.md                  # ✅ Primary project readme
NAMING_STANDARDS.md        # ✅ Standards docs UPPERCASE
DATABASE_MIGRATION.md      # ✅ Guide documents UPPERCASE
CONSTANTS_INVENTORY.md     # ✅ Reference docs UPPERCASE

docs/api-reference.md      # ✅ Sub-docs kebab-case
docs/setup-guide.md        # ✅ Guide sub-docs
backend/README.md          # ✅ Directory-specific readme
```

### Heading Styles
```markdown
# Main Title (Title Case)
## Section Heading (Title Case)
### Subsection Heading (Sentence case)

✅ CORRECT:
# Evidence Extraction Platform
## Installation Guide
### Installing Python dependencies

❌ INCORRECT:
# evidence extraction platform     (not title case)
## installation guide               (not title case)
### Installing Python Dependencies  (should be sentence case)
```

---

## ⚠️ Violations & Exceptions

### Current Known Violations (To Be Fixed)

| File | Line | Issue | Current | Should Be | Priority |
|------|------|-------|---------|-----------|----------|
| `forensic_pipeline_advanced.py` | 784 | Local constant scope | `USE_DEMO = True` | `_USE_DEMO_MODE = True` | LOW |
| `forensic_web_app.py` | 224 | Helper function clarity | `_llm_generate_section()` | `_generate_llm_report_section()` | MEDIUM |
| `forensic_web_app.py` | 296 | Abbreviated parameters | `canvas_obj, doc_obj` | `reportlab_canvas, reportlab_doc` | MEDIUM |
| `forensic_web_app.py` | 317 | Abbreviated function name | `_fmt_size()` | `_format_file_size()` | MEDIUM |

### Approved Exceptions

**1. External Library APIs**
```python
# reportlab API - must match library convention
doc.build(story, onFirstPage=_pdf_page_header)  # ✅ camelCase OK
p = Paragraph(text, style)                       # ✅ Single letter OK

# ChromaDB API
collection.add(metadatas=[...])                  # ✅ Library convention

# OpenAI API
response = client.chat.completions.create(       # ✅ Library convention
    max_tokens=100,
    temperature=0.7
)
```

**2. Well-Known Acronyms**
```python
# Keep acronyms uppercase in class names
class EWFImgInfo:  # ✅ EWF = Expert Witness Format
class RAGEngine:   # ✅ RAG = Retrieval-Augmented Generation
class LLMClient:   # ✅ LLM = Large Language Model

# Lowercase in function/variable names
ewf_image_path = "/path/to/image.e01"  # ✅
rag_response = query_rag_engine()       # ✅
llm_model = "gpt-4"                     # ✅
```

**3. Mathematical Variables**
```python
# Single letters OK for math/algorithms
def calculate_entropy(data: bytes) -> float:
    p = probability_distribution(data)  # ✅ Standard math notation
    h = -sum(p_i * log2(p_i) for p_i in p)  # ✅ Entropy symbol
    return h
```

**4. Loop Iterators**
```python
# Simple loops: single letters OK
for i in range(10):           # ✅
    process_item(i)

for i, item in enumerate(items):  # ✅
    print(f"{i}: {item}")

# Complex loops: descriptive names preferred
for file_index, suspicious_file in enumerate(suspicious_files):  # ✅ Better
    analyze_file(suspicious_file, index=file_index)
```

---

## 🎯 Quick Reference Checklist

### Before Committing Code:
- [ ] All Python files use `snake_case.py`
- [ ] All constants use `ALL_CAPS_WITH_UNDERSCORES`
- [ ] All functions use `snake_case` with action verbs
- [ ] All classes use `PascalCase`
- [ ] No abbreviations except well-known acronyms
- [ ] Private functions/variables use `_leading_underscore`
- [ ] Documentation files follow `README.md` or `GUIDE_NAME.md` pattern
- [ ] SQL tables/columns use `snake_case`
- [ ] API endpoints use `kebab-case`
- [ ] JSON keys use `snake_case`

### Naming Decision Tree:
```
Is it a...
├─ File?
│  ├─ Python? → snake_case.py
│  ├─ React Component? → PascalCase.tsx
│  ├─ Config? → lowercase.json
│  └─ Docs? → UPPERCASE.md or kebab-case.md
│
├─ Constant?
│  ├─ Public? → ALL_CAPS_WITH_UNDERSCORES
│  └─ Private? → _ALL_CAPS_WITH_UNDERSCORES
│
├─ Function?
│  ├─ Public? → snake_case_verb_first
│  └─ Helper? → _snake_case_verb_first
│
├─ Class? → PascalCase
│
├─ Variable?
│  ├─ Public? → snake_case
│  └─ Private? → _snake_case
│
└─ Database?
   ├─ Table? → snake_case_plural
   ├─ Column? → snake_case_singular
   └─ API endpoint? → /kebab-case/path
```

---

## 📚 References

- **PEP 8** – Style Guide for Python Code: https://peps.python.org/pep-0008/
- **Google Python Style Guide**: https://google.github.io/styleguide/pyguide.html
- **React Naming Conventions**: https://react.dev/learn/naming-components
- **SQL Naming Conventions**: https://www.sqlstyle.guide/

---

**Last Updated:** March 8, 2026  
**Compliance Rate:** 95.2% → Target: 100%  
**Next Review:** After fixing identified violations
