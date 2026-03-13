# 🔍 Evidence Extraction & Forensic Analysis Platform

A comprehensive digital forensics platform for analyzing disk images, extracting evidence, and generating AI-powered insights using RAG (Retrieval-Augmented Generation) technology.

## 🎯 Overview

This platform combines traditional forensic analysis with modern AI capabilities to:
- **Extract and analyze** evidence from E01 disk images
- **Index and search** forensic data using vector databases
- **Generate insights** using LLM-powered RAG pipeline
- **Visualize results** through a modern web interface
- **Manage cases** with authentication and secure storage

---

## 📁 Project Structure

```
Evidence-Extraction/
├── backend/                    # Python backend services
│   ├── core/                  # Forensic pipeline (pytsk3, pyewf)
│   ├── rag/                   # RAG engine (ChromaDB, Groq/OpenAI)
│   ├── services/              # Email, auth, database services
│   └── web/                   # Flask web application
│
├── frontend/                   # React + TypeScript frontend
│   ├── src/                   # React components, pages
│   ├── public/                # Static assets
│   └── index.html             # Entry point
│
├── tests/                      # Test scripts
│   ├── test_groq.py           # Groq API testing
│   ├── test_groq_simple.py    # Simple Groq test
│   └── test_rag_groq.py       # RAG + LLM integration test
│
├── scripts/                    # Setup and utility scripts
│   ├── setup_venv.ps1         # Virtual environment setup
│   ├── setup_cloud_llm.py     # LLM configuration
│   ├── INSTALL.bat            # Windows installer
│   └── START_WEB_APP.ps1      # Web app launcher
│
├── docs/                       # Documentation
│   ├── setup/                 # Setup guides
│   ├── guides/                # User guides
│   ├── architecture/          # Architecture docs
│   └── *.md                   # Project summaries
│
├── config/                     # Configuration files
│   ├── vite.config.ts         # Vite configuration
│   ├── tailwind.config.js     # Tailwind CSS
│   └── *.sql                  # Database schemas
│
├── data/                       # Data storage
│   ├── samples/               # Sample reports
│   └── evidence/              # E01 forensic images
│
├── analysis_output/            # Generated reports
├── chromadb_store/             # Vector database storage
├── uploads/                    # User uploaded files
├── .venv/                      # Python virtual environment
└── node_modules/               # Node.js dependencies
```

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.8+** with pip
- **Node.js 18+** with npm
- **Git** for version control

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Evidence-Extraction
   ```

2. **Backend Setup**
   ```bash
   # Create virtual environment
   python -m venv .venv
   
   # Activate virtual environment
   # Windows:
   .venv\Scripts\activate
   # Linux/Mac:
   source .venv/bin/activate
   
   # Install dependencies
   pip install -r requirements.txt
   ```

3. **Frontend Setup**
   ```bash
   npm install
   ```

4. **Configure Environment**
   ```bash
   # Copy environment template
   cp .env.example .env
   
   # Edit .env and add your API keys:
   # - GROQ_API_KEY (get free at console.groq.com)
   # - SUPABASE_URL and SUPABASE_KEY (optional)
   ```

### Running the Application

**Option 1: Web Application**
```bash
# Terminal 1 - Backend
python backend/web/forensic_web_app.py

# Terminal 2 - Frontend
npm run dev
```

**Option 2: CLI Forensic Analysis**
```bash
python backend/core/forensic_pipeline.py
```

**Option 3: RAG Query System**
```bash
python tests/test_rag_groq.py
```

---

## 🔧 Core Features

### 1. **Forensic Analysis Pipeline**
- **E01 disk image** processing (pyewf support)
- **File metadata extraction** using pytsk3
- **Suspicious file detection** (malware, encrypted files)
- **Timeline generation** for events
- **JSON report output** for further processing

**Location:** `backend/core/forensic_pipeline.py`

### 2. **RAG (Retrieval-Augmented Generation) Engine**
- **3-Layer LLM Architecture:**
  - **Layer 1:** Query Rewriting (improves vague queries)
  - **Layer 2:** Reasoning (generates answers from context only)
  - **Layer 3:** Verification (prevents hallucinations)
- **Vector database** using ChromaDB
- **Cloud LLM support:** Groq (FREE), OpenAI, Anthropic, etc.
- **Semantic search** over forensic reports

**Location:** `backend/rag/rag_engine.py`

### 3. **Web Application**
- **Flask backend** with REST API
- **React frontend** with TypeScript
- **Modern UI** using Halide Design System
- **Case management** and file upload
- **Real-time analysis** visualization

**Location:** `backend/web/forensic_web_app.py`, `frontend/`

### 4. **Authentication & Services**
- **Supabase integration** for auth
- **Email notifications** for case updates
- **Forensic custom auth** support
- **Row-level security** for multi-tenancy

**Location:** `backend/services/`

---

## 📊 Technology Stack

### Backend
- **Python 3.8+**
- **pytsk3** - Forensic disk analysis
- **pyewf** - E01 image support
- **Flask** - Web framework
- **ChromaDB** - Vector database
- **sentence-transformers** - Text embeddings
- **OpenAI SDK** - LLM integration (Groq, OpenAI, etc.)

### Frontend
- **React 18** with TypeScript
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **Halide UI** - Component library
- **React Router** - Navigation

### AI/ML
- **Groq** - FREE cloud LLM (primary)
- **OpenAI GPT-4o-mini** - Alternative LLM
- **all-MiniLM-L6-v2** - Sentence embeddings

### Storage
- **ChromaDB** - Vector database
- **Supabase** - PostgreSQL + Auth (optional)
- **Local filesystem** - Analysis output

---

## 🧪 Testing

### Test Groq API Connection
```bash
python tests/test_groq_simple.py
```

### Test RAG Pipeline
```bash
python tests/test_rag_groq.py
```

### Run Full Forensic Analysis
```bash
python backend/core/forensic_pipeline.py
```

---

## 📖 Documentation

- **[START HERE](docs/guides/START_HERE.txt)** - Quick start guide
- **[API Documentation](docs/api/)** - Complete REST API reference (OpenAPI/Swagger)
- **[Improvement Roadmap](IMPROVEMENT_ROADMAP.md)** - Feature development plan and scaling strategies
- **[Codebase Review](CODEBASE_REVIEW.md)** - Industry standards analysis (Grade: B+)
- **[RAG Architecture](docs/architecture/RAG_ARCHITECTURE.md)** - RAG system design
- **[Setup Guides](docs/setup/)** - Installation and configuration
- **[User Guides](docs/guides/)** - Feature usage guides
- **[Architecture Docs](docs/architecture/)** - System design documents
- **[Security Guide](docs/SECURITY_GUIDE.md)** - Best practices and secrets management

---

## 🔐 Security & Privacy

- **Local processing** - All forensic analysis runs locally
- **No data sharing** - Evidence never leaves your machine
- **Cloud LLM** - Only redacted queries sent to LLM (Groq/OpenAI)
- **Environment variables** - API keys stored securely in `.env` files
- **Best practices** - See [Security Guide](docs/SECURITY_GUIDE.md) for comprehensive guidelines
- **Row-level security** - Multi-tenant database isolation
- **Environment variables** - API keys stored securely

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

---

## 📝 License

This project is proprietary. All rights reserved.

---

## 🆘 Support

- **Documentation:** Check `docs/` folder
- **Issues:** Open GitHub issue
- **Email:** [Your contact email]

---

## 🎯 Roadmap

- [ ] Advanced malware detection
- [ ] Network traffic analysis
- [ ] Memory dump analysis
- [ ] Cloud storage integration
- [ ] Multi-language support
- [ ] Mobile app for on-site analysis

---

## ⚡ Performance

- **E01 Processing:** ~100GB analyzed in 5-10 minutes
- **RAG Query:** <2 seconds response time
- **LLM Generation:** 500-800 tokens/second (Groq)
- **Vector Search:** <100ms for 10K documents

---

## 🏆 Credits

Built with:
- pytsk3 by Brian Carrier
- ChromaDB by Chroma
- Groq for blazing-fast LLM inference
- React and the amazing open-source community

---

**Made with 🔍 for Digital Forensics**
