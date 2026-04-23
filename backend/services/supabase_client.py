"""
SUPABASE CLIENT — Database Integration for Forensic Analysis
Handles storing analysis results, user data, and report history in Supabase
"""

import os
from typing import Dict, Any, List, Optional
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables — try backend/services/.env first, then project root
# File is at: backend/services/supabase_client.py
# .parent       -> backend/services/
# .parent.parent -> backend/
# .parent.parent.parent -> project root  (Evidence-Extraction/)
env_path = Path(__file__).parent / '.env'
if not env_path.exists():
    env_path = Path(__file__).parent.parent.parent / '.env'
load_dotenv(dotenv_path=env_path, override=True)

# Graceful import with fallback — compatible with supabase-py v1 and v2
try:
    from supabase import create_client
    try:
        from supabase import Client  # available in v1 and v2
    except ImportError:
        from supabase._sync.client import SyncClient as Client  # v2 fallback
    HAS_SUPABASE = True
except ImportError:
    HAS_SUPABASE = False
    create_client = None  # type: ignore
    Client = None  # type: ignore

# Supabase configuration
SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_KEY", os.getenv("SUPABASE_KEY", ""))

_supabase_client: Any = None


def get_supabase_client() -> Any:
    """Get or create Supabase client instance."""
    if not HAS_SUPABASE:
        raise ImportError("Supabase not installed. Run: pip install supabase")
    
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError(
            "Supabase credentials not configured. "
            "Please add SUPABASE_URL and SUPABASE_KEY to .env file"
        )
    
    global _supabase_client
    if _supabase_client is None:
        _supabase_client = create_client(SUPABASE_URL, SUPABASE_KEY)  # type: ignore
        print("[Supabase] Connected successfully")
    
    return _supabase_client


def is_configured() -> bool:
    """Check if Supabase is properly configured."""
    return HAS_SUPABASE and bool(SUPABASE_URL) and bool(SUPABASE_KEY)


# ═══════════════════════════════════════════════════════════════════════════
#  CASE MANAGEMENT OPERATIONS
# ═══════════════════════════════════════════════════════════════════════════

def create_case(case_number: str, investigator_uid: str, case_name: Optional[str] = None) -> Dict[str, Any]:
    """
    Create a new forensic case.
    
    Args:
        case_number: The mandatory case number (e.g., 'CRIME-2026-001')
        investigator_uid: The UID of the user creating the case
        case_name: Optional descriptive name for the case
        
    Returns:
        The created case data
    """
    if not is_configured():
        raise RuntimeError("Supabase not configured")
    
    supabase = get_supabase_client()
    
    # Generate unique ID for this case internally
    import uuid
    case_id = f"CASE-{uuid.uuid4().hex[:8].upper()}"
    
    data = {
        "case_id": case_id,
        "case_number": case_number,
        "case_name": case_name,
        "investigator_uid": investigator_uid.upper(),
        "status": "Open",
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat(),
    }
    
    try:
        response = supabase.table("forensic_cases").insert(data).execute()
        print(f"[Supabase] Created new case: {case_number} ({case_id})")
        return response.data[0] if response.data else data
    except Exception as e:
        print(f"[Supabase] Error creating case: {e}")
        raise

def get_user_cases(investigator_uid: str) -> List[Dict[str, Any]]:
    """Get all cases for a specific user."""
    if not is_configured():
        raise RuntimeError("Supabase not configured")
    
    supabase = get_supabase_client()
    
    try:
        response = supabase.table("forensic_cases").select("*").eq("investigator_uid", investigator_uid.upper()).order("created_at", desc=True).execute()
        return response.data  # type: ignore
    except Exception as e:
        print(f"[Supabase] Error fetching cases: {e}")
        return []

# ═══════════════════════════════════════════════════════════════════════════
#  DATABASE OPERATIONS
# ═══════════════════════════════════════════════════════════════════════════

def save_analysis_report(
    analysis_id: str,
    image_name: str,
    report_data: Dict[str, Any],
    summary: str,
    user_id: Optional[str] = None,
    case_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    Save forensic analysis report to Supabase.
    
    Args:
        analysis_id: Unique identifier for the analysis
        image_name: Name of the disk image analyzed
        report_data: Complete forensic report JSON
        summary: Text summary of findings
        user_id: Optional user identifier
        case_id: The ID of the case this report belongs to
    
    Returns:
        Response from Supabase insert operation
    """
    if not is_configured():
        raise RuntimeError("Supabase not configured")
    
    supabase = get_supabase_client()
    
    data = {
        "analysis_id": analysis_id,
        "image_name": image_name,
        "report_data": report_data,
        "summary": summary,
        "user_id": user_id,
        "case_id": case_id,
        "created_at": datetime.utcnow().isoformat(),
        "file_count": report_data.get("file_count", 0),
        "total_size": report_data.get("total_size", 0),
    }
    
    try:
        response = supabase.table("forensic_reports").insert(data).execute()
        print(f"[Supabase] Saved analysis report: {analysis_id}")
        return response.data  # type: ignore
    except Exception as e:
        print(f"[Supabase] Error saving report: {e}")
        raise


def get_analysis_report(analysis_id: str) -> Optional[Dict[str, Any]]:
    """
    Retrieve a specific analysis report by ID.
    
    Args:
        analysis_id: Unique identifier for the analysis
    
    Returns:
        Report data or None if not found
    """
    if not is_configured():
        raise RuntimeError("Supabase not configured")
    
    supabase = get_supabase_client()
    
    try:
        response = supabase.table("forensic_reports").select("*").eq("analysis_id", analysis_id).execute()
        return response.data[0] if response.data else None  # type: ignore
    except Exception as e:
        print(f"[Supabase] Error retrieving report: {e}")
        return None


def list_analysis_reports(
    limit: int = 50,
    user_id: Optional[str] = None,
    case_id: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    List all analysis reports, optionally filtered by user or case.
    
    Args:
        limit: Maximum number of reports to return
        user_id: Optional user filter
        case_id: Optional case filter
    
    Returns:
        List of report summaries
    """
    if not is_configured():
        raise RuntimeError("Supabase not configured")
    
    supabase = get_supabase_client()
    
    try:
        query = supabase.table("forensic_reports").select("analysis_id, image_name, created_at, file_count, total_size, case_id")
        
        if user_id:
            query = query.eq("user_id", user_id)
        if case_id:
            query = query.eq("case_id", case_id)
        
        response = query.order("created_at", desc=True).limit(limit).execute()
        return response.data  # type: ignore
    except Exception as e:
        print(f"[Supabase] Error listing reports: {e}")
        return []


def delete_analysis_report(analysis_id: str) -> bool:
    """
    Delete an analysis report from Supabase.
    
    Args:
        analysis_id: Unique identifier for the analysis
    
    Returns:
        True if successful, False otherwise
    """
    if not is_configured():
        raise RuntimeError("Supabase not configured")
    
    supabase = get_supabase_client()
    
    try:
        supabase.table("forensic_reports").delete().eq("analysis_id", analysis_id).execute()
        print(f"[Supabase] Deleted analysis report: {analysis_id}")
        return True
    except Exception as e:
        print(f"[Supabase] Error deleting report: {e}")
        return False


def save_rag_query(
    analysis_id: str,
    query: str,
    response: str,
    chunks_used: int
) -> Dict[str, Any]:
    """
    Save RAG query history to Supabase for analytics.
    
    Args:
        analysis_id: Associated analysis ID
        query: User's question
        response: RAG system's answer
        chunks_used: Number of context chunks retrieved
    
    Returns:
        Response from Supabase insert operation
    """
    if not is_configured():
        raise RuntimeError("Supabase not configured")
    
    supabase = get_supabase_client()
    
    data = {
        "analysis_id": analysis_id,
        "query": query,
        "response": response,
        "chunks_used": chunks_used,
        "created_at": datetime.utcnow().isoformat(),
    }
    
    try:
        result = supabase.table("rag_queries").insert(data).execute()
        return result.data  # type: ignore
    except Exception as e:
        print(f"[Supabase] Error saving RAG query: {e}")
        raise


# ═══════════════════════════════════════════════════════════════════════════
#  DATABASE SCHEMA SETUP (Run once to create tables)
# ═══════════════════════════════════════════════════════════════════════════

def get_schema_sql() -> str:
    """
    Returns SQL schema for creating required Supabase tables.
    Copy and run this in your Supabase SQL Editor.
    """
    return """
-- Forensic Reports Table
CREATE TABLE IF NOT EXISTS forensic_reports (
    id BIGSERIAL PRIMARY KEY,
    analysis_id TEXT UNIQUE NOT NULL,
    image_name TEXT NOT NULL,
    report_data JSONB NOT NULL,
    summary TEXT,
    user_id TEXT,
    file_count INTEGER DEFAULT 0,
    total_size BIGINT DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- RAG Queries Table
CREATE TABLE IF NOT EXISTS rag_queries (
    id BIGSERIAL PRIMARY KEY,
    analysis_id TEXT NOT NULL,
    query TEXT NOT NULL,
    response TEXT NOT NULL,
    chunks_used INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    FOREIGN KEY (analysis_id) REFERENCES forensic_reports(analysis_id) ON DELETE CASCADE
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_forensic_reports_analysis_id ON forensic_reports(analysis_id);
CREATE INDEX IF NOT EXISTS idx_forensic_reports_user_id ON forensic_reports(user_id);
CREATE INDEX IF NOT EXISTS idx_forensic_reports_created_at ON forensic_reports(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_rag_queries_analysis_id ON rag_queries(analysis_id);

-- Enable Row Level Security (optional, for multi-user)
ALTER TABLE forensic_reports ENABLE ROW LEVEL SECURITY;
ALTER TABLE rag_queries ENABLE ROW LEVEL SECURITY;

-- Create policies (allow all for now - customize based on your needs)
CREATE POLICY "Enable all access for forensic_reports" ON forensic_reports FOR ALL USING (true);
CREATE POLICY "Enable all access for rag_queries" ON rag_queries FOR ALL USING (true);
"""


if __name__ == "__main__":
    print("═" * 80)
    print(" SUPABASE CLIENT - SETUP INSTRUCTIONS")
    print("═" * 80)
    print("\n1. Go to https://app.supabase.com and create a project")
    print("2. Copy your project URL and anon key from Settings > API")
    print("3. Add them to the .env file in this directory")
    print("\n4. Run this SQL in your Supabase SQL Editor:\n")
    print(get_schema_sql())
    print("\n" + "═" * 80)
    
    if is_configured():
        print("\n[SUCCESS] Supabase is configured!")
        print(f"URL: {SUPABASE_URL}")
        try:
            client = get_supabase_client()
            print("[SUCCESS] Connection successful!")
        except Exception as e:
            print(f"[FAILURE] Connection failed: {e}")
    else:
        print("\n[FAILURE] Supabase not configured yet. Please update .env file.")
