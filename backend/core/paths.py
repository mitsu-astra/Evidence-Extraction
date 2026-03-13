"""
Centralized path configuration for the Evidence Extraction platform.
Eliminates duplicate BASE_DIR patterns across modules.
"""

import os
from pathlib import Path

# ── Project Structure ────────────────────────────────────────────────────────
# PROJECT_ROOT/
#   ├── backend/
#   │   ├── core/
#   │   ├── rag/
#   │   ├── services/
#   │   └── web/
#   ├── frontend/
#   ├── chromadb_store/       (RAG vector database)
#   ├── uploads/              (Web app uploads)
#   └── analysis_output/      (Forensic reports)

# Get project root (3 levels up from this file: backend/core/paths.py)
_CURRENT_FILE = Path(__file__).resolve()
PROJECT_ROOT = _CURRENT_FILE.parent.parent.parent

# Backend directories
BACKEND_ROOT = PROJECT_ROOT / "backend"
CORE_ROOT = BACKEND_ROOT / "core"
RAG_ROOT = BACKEND_ROOT / "rag"
SERVICES_ROOT = BACKEND_ROOT / "services"
WEB_ROOT = BACKEND_ROOT / "web"

# Data directories (at project root level)
CHROMADB_DIR = PROJECT_ROOT / "chromadb_store"
UPLOAD_FOLDER = PROJECT_ROOT / "uploads"
OUTPUT_FOLDER = PROJECT_ROOT / "analysis_output"

# Legacy string paths (for backward compatibility with os.path code)
CHROMADB_DIR_STR = str(CHROMADB_DIR)
UPLOAD_FOLDER_STR = str(UPLOAD_FOLDER)
OUTPUT_FOLDER_STR = str(OUTPUT_FOLDER)

# Create directories if they don't exist
CHROMADB_DIR.mkdir(exist_ok=True)
UPLOAD_FOLDER.mkdir(exist_ok=True)
OUTPUT_FOLDER.mkdir(exist_ok=True)


def get_project_root() -> Path:
    """Get the project root directory."""
    return PROJECT_ROOT


def get_upload_path(filename: str) -> Path:
    """Get full path for an uploaded file."""
    return UPLOAD_FOLDER / filename


def get_output_path(filename: str) -> Path:
    """Get full path for an analysis output file."""
    return OUTPUT_FOLDER / filename


def ensure_directories_exist() -> None:
    """Ensure all required directories exist."""
    CHROMADB_DIR.mkdir(exist_ok=True)
    UPLOAD_FOLDER.mkdir(exist_ok=True)
    OUTPUT_FOLDER.mkdir(exist_ok=True)


# Export commonly used values for convenience
__all__ = [
    'PROJECT_ROOT',
    'BACKEND_ROOT',
    'CORE_ROOT',
    'RAG_ROOT',
    'SERVICES_ROOT',
    'WEB_ROOT',
    'CHROMADB_DIR',
    'UPLOAD_FOLDER',
    'OUTPUT_FOLDER',
    'CHROMADB_DIR_STR',
    'UPLOAD_FOLDER_STR',
    'OUTPUT_FOLDER_STR',
    'get_project_root',
    'get_upload_path',
    'get_output_path',
    'ensure_directories_exist',
]
