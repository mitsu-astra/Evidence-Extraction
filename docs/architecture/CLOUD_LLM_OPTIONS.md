# Cloud LLM Options for RAG (No Local Hosting)

## Why Cloud LLMs?

✅ **No device needs to stay on**  
✅ **No GPU required**  
✅ **Instant scalability**  
✅ **Professional-grade infrastructure**  
✅ **Pay only for what you use**

---

## 🏆 Recommended Options

### 1️⃣ **OpenAI (Easiest - Already Configured!)**

**Best for:** Production use, reliability, quality

```python
from rag_engine import configure_llm

configure_llm(
    api_key="sk-...",  # Get from https://platform.openai.com/api-keys
    model="gpt-4o-mini"  # Fast + affordable
)
```

**Pricing:**
- gpt-4o-mini: ~$0.15 per 1M input tokens
- **Your cost: ~$7/month for 100 queries/day**

**Pros:**
- ✅ Already implemented in your code
- ✅ Best quality/cost ratio
- ✅ Extremely reliable (99.9% uptime)
- ✅ Fast responses (<2 seconds)

**Cons:**
- ❌ Requires API key
- ❌ Usage-based pricing

**Setup:**
```bash
# 1. Get free API key: https://platform.openai.com/signup
# 2. Set environment variable
export OPENAI_API_KEY="sk-..."

# 3. You're done! Code works immediately
```

---

### 2️⃣ **Groq (FASTEST & FREE Tier!)**

**Best for:** Speed, free tier, lightning-fast responses

```python
from rag_engine import configure_llm

configure_llm(
    api_key="gsk_...",  # Free from https://console.groq.com
    base_url="https://api.groq.com/openai/v1",
    model="llama-3.3-70b-versatile"
)
```

**Pricing:**
- **FREE tier: 30 requests/minute**
- Pro: $0.59 per 1M tokens (4x cheaper than OpenAI!)

**Pros:**
- ✅ **FREE tier** (generous limits)
- ✅ **EXTREMELY fast** (18x faster than OpenAI)
- ✅ Great quality (Llama 3.1 70B)
- ✅ OpenAI-compatible API

**Cons:**
- ❌ Rate limits on free tier
- ❌ Less battle-tested than OpenAI

**Setup:**
```bash
# 1. Sign up: https://console.groq.com
# 2. Copy API key
# 3. Use code above
```

---

### 3️⃣ **Google Gemini (FREE & Generous)**

**Best for:** Free usage, Google ecosystem integration

```python
from rag_engine import configure_llm

# Gemini uses different client, add this adapter:
import google.generativeai as genai
genai.configure(api_key="your-api-key")

# Or use OpenRouter to access Gemini through OpenAI-compatible API
configure_llm(
    api_key="sk-or-...",  # From https://openrouter.ai
    base_url="https://openrouter.ai/api/v1",
    model="google/gemini-2.0-flash-exp:free"
)
```

**Pricing:**
- **FREE tier: 60 requests/minute**
- Paid: $0.075 per 1M tokens (very cheap)

**Pros:**
- ✅ Very generous free tier
- ✅ Good multilingual support
- ✅ Fast responses

**Cons:**
- ❌ Slightly different API (use OpenRouter for compatibility)
- ❌ Less documentation

---

### 4️⃣ **OpenRouter (ALL MODELS IN ONE PLACE)**

**Best for:** Flexibility, trying different models, fallbacks

```python
from rag_engine import configure_llm

configure_llm(
    api_key="sk-or-...",  # From https://openrouter.ai/keys
    base_url="https://openrouter.ai/api/v1",
    model="anthropic/claude-3.5-sonnet"  # Or any other model
)
```

**Available Models (70+ options):**
- `anthropic/claude-3.5-sonnet` - Best reasoning
- `google/gemini-2.0-flash-exp:free` - FREE
- `meta-llama/llama-3.1-70b-instruct:free` - FREE
- `openai/gpt-4o-mini` - Balanced
- `mistralai/mistral-large` - European option

**Pricing:**
- Many FREE models
- Paid models: competitive pricing
- **No vendor lock-in**

**Pros:**
- ✅ Access to 70+ models through one API
- ✅ Many free options
- ✅ Automatic fallbacks
- ✅ OpenAI-compatible

**Cons:**
- ❌ Slightly higher latency (routing layer)

**Setup:**
```bash
# 1. Sign up: https://openrouter.ai
# 2. Add $5 credit (optional, many models are free)
# 3. Use code above
```

---

### 5️⃣ **Anthropic Claude (Best Quality)**

**Best for:** Highest quality reasoning, safety-critical applications

```python
# Direct Anthropic API (different client)
# Or use through OpenRouter (easier):
configure_llm(
    api_key="sk-or-...",
    base_url="https://openrouter.ai/api/v1",
    model="anthropic/claude-3.5-sonnet"
)
```

**Pricing:**
- Claude 3.5 Sonnet: $3 per 1M input tokens
- **Your cost: ~$15/month for 100 queries/day**

**Pros:**
- ✅ Best reasoning quality
- ✅ Excellent at following instructions
- ✅ 200K context window
- ✅ Very safe outputs

**Cons:**
- ❌ More expensive than GPT-4o-mini
- ❌ Requires different client (use OpenRouter)

---

### 6️⃣ **Azure OpenAI (Enterprise)**

**Best for:** Corporate environments, compliance requirements

```python
from rag_engine import configure_llm

configure_llm(
    api_key="your-azure-key",
    base_url="https://your-resource.openai.azure.com/openai/deployments/gpt-4o-mini",
    model="gpt-4o-mini"
)
```

**Pricing:**
- Same as OpenAI pricing
- Enterprise billing

**Pros:**
- ✅ Microsoft Azure integration
- ✅ Enterprise SLAs
- ✅ Data residency compliance
- ✅ Private endpoints

**Cons:**
- ❌ More complex setup
- ❌ Requires Azure subscription

---

## 💰 Cost Comparison (100 queries/day)

| Provider | Model | Monthly Cost | Speed | Quality |
|----------|-------|--------------|-------|---------|
| **Groq** | Llama 3.1 70B | **FREE** | ⚡⚡⚡ | ★★★★☆ |
| **Gemini** | 2.0 Flash | **FREE** | ⚡⚡☆ | ★★★★☆ |
| **OpenRouter** | Many free models | **FREE** | ⚡⚡☆ | ★★★★☆ |
| **OpenAI** | GPT-4o-mini | **$7** | ⚡⚡☆ | ★★★★★ |
| **Anthropic** | Claude 3.5 | **$15** | ⚡⚡☆ | ★★★★★ |

---

## 🎯 My Recommendation for You

### **Start with Groq (FREE + FAST):**

```python
from rag_engine import configure_llm

configure_llm(
    api_key="gsk_...",  # Get free from console.groq.com
    base_url="https://api.groq.com/openai/v1",
    model="llama-3.3-70b-versatile"
)
```

**Why?**
- ✅ FREE tier (30 req/min = 43,200/day!)
- ✅ 18x faster than OpenAI
- ✅ Great quality
- ✅ No credit card needed for free tier
- ✅ Your code works without changes

**Then upgrade to OpenAI if you need:**
- Better reasoning
- More complex queries
- Higher rate limits

---

## 📋 Setup Guide (Step-by-Step)

### Option 1: Groq (Recommended - FREE)

```bash
# Step 1: Sign up at https://console.groq.com
# Step 2: Copy your API key (starts with gsk_...)
# Step 3: In your code:
```

```python
from rag_engine import configure_llm, query_forensic_report_enhanced

configure_llm(
    api_key="gsk_YOUR_KEY_HERE",
    base_url="https://api.groq.com/openai/v1",
    model="llama-3.3-70b-versatile"
)

# Test it
answer, metadata = query_forensic_report_enhanced(
    collection_name="forensic_20260307_144530",
    query="What suspicious files were found?"
)
print(answer)
```

### Option 2: OpenAI (Most Reliable)

```bash
# Step 1: Get API key from https://platform.openai.com/api-keys
# Step 2: Set environment variable
export OPENAI_API_KEY="sk-..."  # Linux/Mac
$env:OPENAI_API_KEY="sk-..."    # Windows

# Step 3: No code changes needed! Already works
```

```python
from rag_engine import configure_llm, query_forensic_report_enhanced

configure_llm(model="gpt-4o-mini")

answer, _ = query_forensic_report_enhanced(
    collection_name="forensic_20260307_144530",
    query="Show me deleted files"
)
```

### Option 3: OpenRouter (Most Flexible)

```bash
# Step 1: Sign up at https://openrouter.ai
# Step 2: Get API key from https://openrouter.ai/keys
# Step 3: Pick a model from https://openrouter.ai/models
```

```python
configure_llm(
    api_key="sk-or-...",
    base_url="https://openrouter.ai/api/v1",
    model="meta-llama/llama-3.1-70b-instruct:free"  # FREE!
)
```

---

## 🔄 Switching Between Providers

You can easily switch providers by just changing configuration:

```python
# Try Groq first (free + fast)
try:
    configure_llm(
        api_key=GROQ_KEY,
        base_url="https://api.groq.com/openai/v1",
        model="llama-3.3-70b-versatile"
    )
except:
    # Fallback to OpenAI
    configure_llm(api_key=OPENAI_KEY, model="gpt-4o-mini")
```

---

## 🚀 Production Architecture (Hybrid)

For best reliability, use multiple providers:

```python
import os
from rag_engine import configure_llm, query_forensic_report_enhanced

# Primary: Groq (fast + free)
GROQ_KEY = os.environ.get("GROQ_API_KEY")
OPENAI_KEY = os.environ.get("OPENAI_API_KEY")

def query_with_fallback(collection_name, query):
    providers = [
        # Try Groq first (free)
        {
            "api_key": GROQ_KEY,
            "base_url": "https://api.groq.com/openai/v1",
            "model": "llama-3.3-70b-versatile"
        },
        # Fallback to OpenAI (paid but reliable)
        {
            "api_key": OPENAI_KEY,
            "model": "gpt-4o-mini"
        }
    ]
    
    for provider in providers:
        try:
            configure_llm(**provider)
            return query_forensic_report_enhanced(
                collection_name=collection_name,
                query=query
            )
        except Exception as e:
            print(f"Provider failed: {e}")
            continue
    
    raise Exception("All providers failed")
```

---

## 📊 Feature Comparison

| Feature | Groq | OpenAI | Gemini | OpenRouter | Anthropic |
|---------|------|--------|--------|------------|-----------|
| **Free Tier** | ✅ | ❌ | ✅ | ✅ (some models) | ❌ |
| **Speed** | ⚡⚡⚡ | ⚡⚡ | ⚡⚡ | ⚡⚡ | ⚡⚡ |
| **Quality** | ★★★★ | ★★★★★ | ★★★★ | ★★★★ | ★★★★★ |
| **Reliability** | ★★★★ | ★★★★★ | ★★★★ | ★★★★ | ★★★★★ |
| **Setup** | Easy | Easy | Medium | Easy | Medium |
| **Cost** | FREE | Low | FREE | FREE-Low | Medium |

---

## 🎓 Summary

**For Your Use Case (Forensic Evidence Analysis):**

1. **Start FREE with Groq** - Get 30 req/min free, lightning fast
2. **Add OpenAI as backup** - Only $7/month, rock solid
3. **Use OpenRouter for flexibility** - Try different models easily

**No local hosting needed!** ☁️

All options work with the code I already wrote - just change the `configure_llm()` call.

---

## 🔗 Quick Links

- **Groq Console:** https://console.groq.com
- **OpenAI API Keys:** https://platform.openai.com/api-keys
- **OpenRouter:** https://openrouter.ai
- **Google AI Studio:** https://ai.google.dev
- **Anthropic Console:** https://console.anthropic.com

---

**Questions?** All these options are **already compatible** with your code! Just change the API configuration.
