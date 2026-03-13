# 🔐 Security Best Practices Guide

Comprehensive security guidelines for the Evidence Extraction Platform.

## 🚨 GitGuardian Alert Response

If you received a GitGuardian alert about exposed secrets:

### Step 1: Identify if it's a Real Secret

**Check the flagged line:**
- Is it in documentation (README, guides)?
- Is it a placeholder example?
- Is it an actual API key/password?

**Real secrets typically:**
- Start with specific prefixes: `sk-`, `gsk_`, `eyJ`
- Are random alphanumeric strings
- Are in `.env` files or hardcoded in code

**False positives typically:**
- Are in `*.md` or `*.txt` documentation
- Contain words like "example", "placeholder", "your-key-here"
- Are generic patterns like "abcd efgh ijkl"

### Step 2: If False Positive

Click **"Mark as false positive"** in GitGuardian email. This tells the system it's safe documentation.

### Step 3: If Real Secret Exposed

**IMMEDIATE ACTIONS (within 1 hour):**

1. **Revoke the compromised credential:**
   - Groq: https://console.groq.com → Delete API key
   - OpenAI: https://platform.openai.com/api-keys → Revoke
   - Gmail: https://myaccount.google.com/apppasswords → Delete
   - Supabase: https://app.supabase.com → Reset service key

2. **Generate new credential:**
   - Create a fresh API key/password
   - Update your local `.env` file
   - Test that it works

3. **Remove from Git history:**
   ```powershell
   # WARNING: This rewrites Git history, coordinate with team
   
   # Using BFG Repo-Cleaner (recommended)
   java -jar bfg.jar --replace-text passwords.txt
   git reflog expire --expire=now --all
   git gc --prune=now --aggressive
   
   # Or using git-filter-repo
   git filter-repo --replace-text passwords.txt
   ```

4. **Force push (if working alone):**
   ```powershell
   git push --force
   ```

5. **Monitor for abuse:**
   - Check API usage dashboard for unusual activity
   - Review logs for unauthorized access
   - Set up billing alerts (if applicable)

---

## 🛡️ Prevention: Never Commit Secrets

### ✅ DO This (Correct Practices)

#### 1. Use Environment Variables

**Good:**
```python
import os

api_key = os.getenv("GROQ_API_KEY")
smtp_password = os.getenv("SENDER_PASSWORD")
```

**Bad:**
```python
api_key = "gsk_abc123xyz456"  # ❌ NEVER DO THIS
smtp_password = "mypassword123"  # ❌ EXPOSED!
```

#### 2. Use .env Files (Properly)

**Project structure:**
```
.
├── .env                # ✅ In .gitignore (actual secrets)
├── .env.example        # ✅ Committed (placeholders only)
└── .gitignore          # ✅ Must contain .env
```

**.gitignore should include:**
```gitignore
# Environment variables
.env
.env.local
.env.*.local
.env.production
.env.development
.env.test

# Backup files that might contain secrets
*.bak
*.backup
*_backup
*.old
```

#### 3. Use .env.example as Template

**.env.example (safe to commit):**
```env
GROQ_API_KEY=your-groq-api-key-here
SENDER_PASSWORD=<your-gmail-app-password>
```

**.env (never commit):**
```env
GROQ_API_KEY=gsk_abc123xyz456def789
SENDER_PASSWORD=wxyzabcdefghijkl
```

#### 4. Validate Before Committing

**Pre-commit checklist:**
```powershell
# Check what you're about to commit
git diff --cached

# Search for potential secrets
git diff --cached | Select-String -Pattern "api[_-]?key|password|secret|token"

# If found, review carefully
```

#### 5. Use Pre-commit Hooks

**Install:**
```powershell
pip install pre-commit
```

**Create .pre-commit-config.yaml:**
```yaml
repos:
  - repo: https://github.com/Yelp/detect-secrets
    rev: v1.4.0
    hooks:
      - id: detect-secrets
        args: ['--baseline', '.secrets.baseline']
        exclude: '.*\.md$'  # Allow placeholders in docs
```

**Initialize:**
```powershell
pre-commit install
pre-commit run --all-files
```

### ❌ DON'T Do This (Common Mistakes)

#### 1. Hardcoding Secrets

```python
# ❌ BAD: Hardcoded
GROQ_API_KEY = "gsk_abc123"

# ✅ GOOD: Environment variable
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
```

#### 2. Committing .env Files

```powershell
# ❌ BAD
git add .env
git commit -m "Add environment config"

# ✅ GOOD
git add .env.example
git commit -m "Add environment template"
```

#### 3. Secrets in Config Files

```json
// ❌ BAD: config.json (committed to Git)
{
  "api_key": "gsk_abc123",
  "password": "secret123"
}

// ✅ GOOD: config.json (template)
{
  "api_key": "${GROQ_API_KEY}",
  "password": "${SENDER_PASSWORD}"
}
```

#### 4. Secrets in Documentation

```markdown
<!-- ❌ BAD: Real key in README -->
## Setup
Run: `export GROQ_API_KEY=gsk_abc123xyz456`

<!-- ✅ GOOD: Placeholder -->
## Setup  
Run: `export GROQ_API_KEY=your-groq-api-key-here`
```

---

## 🔍 Detecting Exposed Secrets

### Manual Scan

```powershell
# Search for potential secrets in your codebase
Get-ChildItem -Recurse -File | Select-String -Pattern "gsk_|sk-|eyJ|password\s*=\s*['\"]"

# Exclude safe files
Get-ChildItem -Recurse -File -Exclude "*.md","*.example" | 
  Select-String -Pattern "api[_-]?key.*['\"][a-zA-Z0-9]{20,}"
```

### Automated Tools

#### 1. **TruffleHog** (Git history scanner)
```powershell
# Install
pip install trufflehog

# Scan entire Git history
trufflehog git file://. --only-verified
```

#### 2. **GitGuardian CLI** (Real-time scanning)
```powershell
# Install
pip install ggshield

# Scan current changes
ggshield secret scan pre-commit

# Scan all Git history
ggshield secret scan repo .
```

#### 3. **detect-secrets** (Pre-commit integration)
```powershell
pip install detect-secrets

# Create baseline
detect-secrets scan > .secrets.baseline

# Audit findings
detect-secrets audit .secrets.baseline
```

#### 4. **GitHub Secret Scanning** (Automatic)
- Enabled by default for public repos
- Detects common secret patterns
- Sends alerts to repo admins

---

## 🏢 Production Security Checklist

### Environment Configuration

- [ ] **Use .env files** for all secrets
- [ ] **Different keys** for dev/staging/prod
- [ ] **.env** in .gitignore
- [ ] **.env.example** committed as template
- [ ] **Validate** .env exists on startup

### API Key Management

- [ ] **Rotate keys** quarterly (or monthly)
- [ ] **Least privilege** - minimum required permissions
- [ ] **Monitor usage** - set up billing alerts
- [ ] **IP whitelisting** (if supported)
- [ ] **Rate limiting** configured

### Code Security

- [ ] **No hardcoded secrets** in Python files
- [ ] **Input validation** on all endpoints
- [ ] **SQL injection** prevention (use ORMs)
- [ ] **XSS protection** in frontend
- [ ] **CSRF tokens** for forms

### Infrastructure

- [ ] **HTTPS/TLS** enabled (use Let's Encrypt)
- [ ] **CORS** configured (whitelist origins)
- [ ] **Rate limiting** (Flask-Limiter)
- [ ] **Firewall** rules configured
- [ ] **Security headers** (CSP, HSTS, etc.)

### Authentication

- [ ] **Strong password policy** (min 12 chars)
- [ ] **Password hashing** (bcrypt/argon2)
- [ ] **Session timeouts** configured
- [ ] **2FA/MFA** for admin accounts
- [ ] **Account lockout** after failed attempts

### Monitoring & Logging

- [ ] **Audit logs** for sensitive operations
- [ ] **Error logging** (no secrets in logs!)
- [ ] **Security alerts** for suspicious activity
- [ ] **Log retention** policy (30-90 days)
- [ ] **Intrusion detection** system

### Data Protection

- [ ] **Encryption at rest** (disk encryption)
- [ ] **Encryption in transit** (TLS 1.3)
- [ ] **Backup encryption** (if cloud storage)
- [ ] **Data retention** policy
- [ ] **GDPR compliance** (if applicable)

---

## 🚀 Secrets Management Solutions

### For Small Teams (Current Project)

**✅ .env files + .gitignore**
- Simple, no external dependencies
- Good for 1-5 developers
- **Current recommendation**

### For Growing Teams (10+ developers)

**Option 1: AWS Secrets Manager**
```python
import boto3

client = boto3.client('secretsmanager', region_name='us-east-1')
secret = client.get_secret_value(SecretId='forensic-platform/groq-key')
GROQ_API_KEY = secret['SecretString']
```

**Option 2: Azure Key Vault**
```python
from azure.keyvault.secrets import SecretClient
from azure.identity import DefaultAzureCredential

credential = DefaultAzureCredential()
client = SecretClient(vault_url="https://your-vault.vault.azure.net", credential=credential)
GROQ_API_KEY = client.get_secret("groq-api-key").value
```

**Option 3: HashiCorp Vault**
```python
import hvac

client = hvac.Client(url='http://127.0.0.1:8200')
client.token = os.getenv('VAULT_TOKEN')
secret = client.secrets.kv.v2.read_secret_version(path='forensic-platform')
GROQ_API_KEY = secret['data']['data']['groq_api_key']
```

### For Enterprise (100+ developers)

**Recommended:** HashiCorp Vault + Infrastructure as Code
- Centralized secret management
- Audit trails for all access
- Dynamic secrets (auto-rotation)
- Fine-grained access control

---

## 📚 Additional Resources

### Tools
- **GitGuardian:** https://www.gitguardian.com/
- **TruffleHog:** https://github.com/trufflesecurity/trufflehog
- **detect-secrets:** https://github.com/Yelp/detect-secrets
- **git-secrets:** https://github.com/awslabs/git-secrets

### Guides
- **OWASP Secrets Management:** https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html
- **GitHub Secret Scanning:** https://docs.github.com/en/code-security/secret-scanning
- **12-Factor App (Config):** https://12factor.net/config

### Learning
- **Security Best Practices:** https://owasp.org/www-project-top-ten/
- **CWE-798 (Hardcoded Credentials):** https://cwe.mitre.org/data/definitions/798.html

---

## 🆘 Emergency Response Plan

### If API Key Compromised

**Hour 1:**
1. Revoke old key immediately
2. Generate new key
3. Update .env locally
4. Test application functionality

**Hour 2-4:**
5. Remove from Git history (if committed)
6. Notify team members
7. Update production environment
8. Monitor for unusual API usage

**Day 1:**
9. Review access logs
10. Check billing/usage for abuse
11. Document incident
12. Update security procedures

**Week 1:**
13. Implement additional controls
14. Train team on prevention
15. Set up automated scanning

---

**Last Updated:** March 7, 2026  
**Review Schedule:** Quarterly  
**Next Review:** June 7, 2026
