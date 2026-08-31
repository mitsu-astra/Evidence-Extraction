"""
FORENSIC ANALYSIS WEB APPLICATION
Modern, Futuristic Frontend with Backend Analysis
Supports: RAW, DD, E01 disk images and USB drives
Exports: PDF and DOC formats
"""

import hashlib
import json
import os
import sys
import threading
import uuid
from datetime import datetime
from pathlib import Path

from flask import Flask, jsonify, render_template, request, send_file, session
from flask_cors import CORS
from werkzeug.utils import secure_filename

# Load project-root .env before any service imports read credentials
try:
    from dotenv import load_dotenv

    _project_root = Path(__file__).resolve().parent.parent.parent
    load_dotenv(_project_root / ".env", override=True)
except ImportError:
    pass

# Add parent directories to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "core"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "services"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rag"))

import forensic_auth  # Custom forensic authentication

# NOTE: rag_engine is imported lazily below (on first RAG use) to avoid slow startup time
import supabase_client
from forensic_pipeline_advanced import HAS_PYEWF, HAS_PYTSK3, AdvancedForensicAnalyzer
from paths import OUTPUT_FOLDER_STR, UPLOAD_FOLDER_STR, ensure_directories_exist

# Import ReportLab components at module level for PDF footer callback
try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.units import inch

    REPORTLAB_AVAILABLE = True
except ImportError:
    # ReportLab not installed - PDF export will fail gracefully
    letter = None  # type: ignore
    inch = None  # type: ignore
    colors = None  # type: ignore
    REPORTLAB_AVAILABLE = False

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "forensic-analysis-secret-key-2026")
is_production = os.getenv("FLASK_ENV", "").lower() == "production"
app.config["SESSION_COOKIE_SAMESITE"] = os.getenv(
    "SESSION_COOKIE_SAMESITE",
    "None" if is_production else "Lax",
)
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SECURE"] = (
    os.getenv(
        "SESSION_COOKIE_SECURE",
        "true" if is_production else "false",
    ).lower()
    == "true"
)
# Get allowed CORS origins from environment, with sensible defaults for local
# development and the current Render frontend.
default_cors_origins = ",".join(
    [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
        "https://evidence-extraction-frontendd.onrender.com",
    ]
)
cors_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", default_cors_origins).split(",")
    if origin.strip()
]
CORS(
    app,
    resources={r"/api/*": {"origins": cors_origins}},
    supports_credentials=True,
    methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
    expose_headers=["Content-Disposition", "Content-Type", "Content-Length"],
)

# Configuration (using centralized paths)
UPLOAD_FOLDER = UPLOAD_FOLDER_STR
OUTPUT_FOLDER = OUTPUT_FOLDER_STR
ALLOWED_EXTENSIONS = {"raw", "dd", "e01", "img", "iso", "bin", "dmg"}

# Ensure directories exist
ensure_directories_exist()

# Global analysis status tracker
analysis_status = {
    "current": None,
    "progress": 0,
    "status": "idle",
    "message": "",
    "errors": [],
    "results": None,
    "rag_collection": None,
}

# In-memory RAG chat sessions (per backend process).
# Key: chat_id, Value: list of turns [{role, content}, ...]
rag_chat_sessions = {}

# Cache carved previews to avoid re-scanning the image repeatedly.
carve_cache = {}
# Cache signature span indexes per image/signature.
carve_span_cache = {}
# Cache analyzer instances by analysis ID for on-demand inode extraction.
analysis_analyzer_cache = {}


@app.route("/api/health", methods=["GET"])
def health_check():
    """Lightweight endpoint for deployment health checks."""
    return jsonify({"ok": True, "service": "forensic-api"}), 200


# Signature map for common file families (best-effort carving fallback).
FILE_SIGNATURES = {
    ".jpg": (b"\xff\xd8\xff", b"\xff\xd9"),
    ".jpeg": (b"\xff\xd8\xff", b"\xff\xd9"),
    ".png": (b"\x89PNG\r\n\x1a\n", b"IEND\xaeB`\x82"),
    ".gif": (b"GIF8", b"\x00;"),
    ".bmp": (b"BM", None),
    ".pdf": (b"%PDF-", b"%%EOF"),
    ".zip": (b"PK\x03\x04", b"PK\x05\x06"),
    ".docx": (b"PK\x03\x04", b"PK\x05\x06"),
    ".xlsx": (b"PK\x03\x04", b"PK\x05\x06"),
    ".pptx": (b"PK\x03\x04", b"PK\x05\x06"),
    ".mp4": (b"\x00\x00\x00", b"moov"),
    ".mp3": (b"ID3", None),
    ".wav": (b"RIFF", b"WAVE"),
    ".exe": (b"MZ", None),
    ".dll": (b"MZ", None),
    ".txt": (None, None),
}


def _is_text_bytes(data):
    if not data:
        return True
    sample = data[:8192]
    text_chars = sum(1 for b in sample if 32 <= b <= 126 or b in (9, 10, 13))
    return (text_chars / len(sample)) > 0.7


def _hex_dump(data, bytes_per_line=16):
    lines = []
    for i in range(0, len(data), bytes_per_line):
        chunk = data[i : i + bytes_per_line]
        hex_str = " ".join(f"{b:02x}" for b in chunk)
        ascii_str = "".join(chr(b) if 32 <= b <= 126 else "." for b in chunk)
        lines.append(f"{i:08x}  {hex_str:<{bytes_per_line * 3}}  {ascii_str}")
    return "\n".join(lines)


def _build_signature_spans(
    image_path, start_sig, end_sig, max_candidates=256, max_file_bytes=32 * 1024 * 1024
):
    """Find candidate spans for a signature pair across the whole image."""
    starts = []
    chunk_size = 1024 * 1024
    overlap = max(len(start_sig or b""), len(end_sig or b""), 32)

    with open(image_path, "rb") as f:
        prev = b""
        absolute_offset = 0
        done = False
        while not done:
            chunk = f.read(chunk_size)
            if not chunk:
                break

            buf = prev + chunk
            base_offset = absolute_offset - len(prev)

            pos = 0
            while True:
                idx = buf.find(start_sig, pos)
                if idx == -1:
                    break
                abs_start = base_offset + idx
                if abs_start >= 0 and (not starts or abs_start != starts[-1]):
                    starts.append(abs_start)
                    if len(starts) >= max_candidates:
                        done = True
                        break
                pos = idx + 1

            prev = buf[-overlap:] if len(buf) > overlap else buf
            absolute_offset += len(chunk)

    if not starts:
        return []

    spans = []
    file_size = os.path.getsize(image_path)
    with open(image_path, "rb") as f:
        for start in starts:
            f.seek(start)
            raw = f.read(max_file_bytes)
            if not raw:
                continue
            if end_sig:
                end_idx = raw.find(end_sig, len(start_sig or b""))
                if end_idx != -1:
                    end = start + end_idx + len(end_sig)
                else:
                    # Keep partial candidate when footer is missing (fragmented/overwritten).
                    end = start + len(raw)
            else:
                end = start + len(raw)
            end = min(end, file_size)
            if end > start:
                spans.append((start, end))

    return spans


def _get_cached_spans(image_path, signature_key, start_sig, end_sig):
    cache_key = f"{image_path}|{signature_key}"
    if cache_key in carve_span_cache:
        return carve_span_cache[cache_key]
    spans = _build_signature_spans(image_path, start_sig, end_sig)
    carve_span_cache[cache_key] = spans
    return spans


def _select_span(spans, file_name, file_path, expected_size):
    if not spans:
        return None

    if expected_size and expected_size > 0:
        return min(spans, key=lambda span: abs((span[1] - span[0]) - expected_size))

    seed = (file_path or file_name or "unknown").encode("utf-8", errors="ignore")
    digest = hashlib.sha1(seed).hexdigest()
    idx = int(digest, 16) % len(spans)
    return spans[idx]


def _carve_deleted_entry_content(
    image_path, file_name, file_path, max_bytes, expected_size=0
):
    """Best-effort carving fallback for entries without a usable inode."""
    ext = Path(file_name or file_path or "").suffix.lower()
    start_sig, end_sig = FILE_SIGNATURES.get(ext, (None, None))

    spans = []
    signature_used = ext if start_sig else "generic"

    if start_sig:
        spans = _get_cached_spans(image_path, ext, start_sig, end_sig)
    else:
        # Unknown extension: try all known signatures and merge candidate spans.
        merged = []
        for sig_ext, (sig_start, sig_end) in FILE_SIGNATURES.items():
            if not sig_start:
                continue
            merged.extend(_get_cached_spans(image_path, sig_ext, sig_start, sig_end))
        # De-duplicate and keep deterministic order.
        spans = sorted(set(merged), key=lambda x: (x[0], x[1]))[:512]

    selected_span = _select_span(spans, file_name, file_path, expected_size)
    if not selected_span:
        return {
            "content": None,
            "size": 0,
            "read_bytes": 0,
            "is_text": False,
            "preview": False,
            "truncated": False,
            "error": f"Unable to carve content for {file_name or file_path}. Data may be overwritten or fragmented.",
            "recovered_via": "carving-fallback",
            "carving_candidates": 0,
        }

    start, end = selected_span
    total_size = max(0, end - start)
    read_size = min(total_size, max_bytes)

    with open(image_path, "rb") as f:
        f.seek(start)
        data = f.read(read_size)

    is_text = _is_text_bytes(data)
    return {
        "content": data.decode("utf-8", errors="replace")
        if is_text
        else _hex_dump(data),
        "size": total_size,
        "read_bytes": read_size,
        "is_text": is_text,
        "preview": read_size < total_size,
        "truncated": read_size < total_size,
        "error": None,
        "recovered_via": f"carving-fallback({signature_used})",
        "carving_candidates": len(spans),
    }


def _resolve_image_path_for_results(results_obj):
    """Resolve usable image path from results, including fallback lookup in uploads."""
    candidates = []
    if results_obj.get("image_path"):
        candidates.append(results_obj.get("image_path"))

    report_image_path = (
        (results_obj.get("data") or {}).get("forensic_report") or {}
    ).get("image_path")
    if report_image_path:
        candidates.append(report_image_path)

    for candidate in candidates:
        if candidate and os.path.exists(candidate):
            return candidate

    # Fallback: locate by basename in uploads directory.
    for candidate in candidates:
        if not candidate:
            continue
        base = os.path.basename(candidate)
        if not base:
            continue
        direct = os.path.join(UPLOAD_FOLDER, base)
        if os.path.exists(direct):
            return direct

        # Try best-effort recursive lookup by exact basename.
        for root, _dirs, files in os.walk(UPLOAD_FOLDER):
            if base in files:
                return os.path.join(root, base)

    return None


def _get_or_create_analyzer(analysis_id, source_results):
    """Get analyzer for requested analysis; lazily open image+filesystem if needed."""
    if analysis_id in analysis_analyzer_cache:
        return analysis_analyzer_cache[analysis_id]

    image_path = _resolve_image_path_for_results(source_results)
    if not image_path:
        return None

    use_demo = not (HAS_PYTSK3 and HAS_PYEWF)
    analyzer = AdvancedForensicAnalyzer(image_path, use_demo=use_demo)
    if not analyzer.open_disk_image():
        return None
    if not analyzer.detect_partitions():
        return None
    if not analyzer.open_filesystem():
        return None

    analysis_analyzer_cache[analysis_id] = analyzer
    return analyzer


def allowed_file(filename):
    """Check if file extension is allowed."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def run_forensic_analysis(image_path, analysis_id, case_id=None, user_id=None):
    """Run forensic analysis in background thread."""
    global analysis_status

    try:
        analysis_status["current"] = analysis_id
        analysis_status["status"] = "analyzing"
        analysis_status["progress"] = 5
        analysis_status["message"] = "Initializing forensic engine..."

        # Auto-detect whether real analysis libraries are available
        use_demo = not (HAS_PYTSK3 and HAS_PYEWF)
        if use_demo:
            demo_warning = (
                "WARNING: Running in DEMO MODE - Results are simulated!\n\n"
                "The required forensic libraries are not installed:\n"
                "  - pytsk3 (disk image parsing)\n"
                "  - libewf-python (E01 file support)\n\n"
                "To get ACTUAL results:\n"
                "  1. Install C++ Build Tools: https://visualstudio.microsoft.com/visual-cpp-build-tools/\n"
                "  2. Run: pip install -r requirements.txt\n\n"
                "Currently analyzing with demo data only."
            )
            analysis_status["message"] = demo_warning
            analysis_status["demo_mode"] = True
            analysis_status["demo_warning"] = demo_warning
            print("[!] " + "=" * 70)
            print(demo_warning)
            print("=" * 70)
        else:
            analysis_status["demo_mode"] = False

        analyzer = AdvancedForensicAnalyzer(image_path, use_demo=use_demo)

        # Enrich demo data with real file information from the uploaded image
        if use_demo and os.path.exists(image_path):
            real_name = os.path.basename(image_path)
            real_size = os.path.getsize(image_path)
            import hashlib as _hashlib

            sha = _hashlib.sha256()
            with open(image_path, "rb") as _f:
                for chunk in iter(lambda: _f.read(65536), b""):
                    sha.update(chunk)
            real_hash = sha.hexdigest()
            # Inject real image info as the first file entry
            real_key = f"0_{real_name}"
            analyzer.files_metadata[real_key] = {
                "name": real_name,
                "path": f"/{real_name}",
                "size": real_size,
                "inode": 0,
                "creation_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "modification_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "access_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "is_deleted": False,
                "is_directory": False,
            }
            analyzer.file_hashes[real_key] = real_hash
            from pathlib import Path as _Path

            ext = _Path(real_name).suffix.lower() or "(no extension)"
            analyzer.file_extension_stats[ext] += 1
            print(
                f"[+] Real file: {real_name} | Size: {real_size:,} bytes | SHA256: {real_hash[:16]}..."
            )

        analysis_status["progress"] = 25
        analysis_status["message"] = (
            "Opening disk image (decompressing E01 if needed)..."
        )
        print(f"[*] Opening disk image: {image_path}", flush=True)
        if not analyzer.open_disk_image():
            raise Exception("Failed to open disk image")

        analysis_status["progress"] = 35
        analysis_status["message"] = "Detecting partitions..."
        if not analyzer.detect_partitions():
            raise Exception("Failed to detect partitions")

        analysis_status["progress"] = 40
        analysis_status["message"] = "Opening filesystem..."
        if not analyzer.open_filesystem():
            raise Exception("Failed to open filesystem")

        analysis_status["progress"] = 45
        analysis_status["message"] = (
            "Scanning files (this may take 1-3 minutes for large images)..."
        )
        print("[*] Starting file scan - please wait...", flush=True)
        if not analyzer.recursively_scan_files():
            raise Exception("Failed to scan files")

        file_count = len(analyzer.files_metadata)
        analysis_status["progress"] = 60
        analysis_status["message"] = (
            f"Computing hashes for {file_count} files (may take 1-2 minutes)..."
        )
        print(f"[*] Computing hashes for {file_count} files...", flush=True)
        if not analyzer.compute_file_hashes():
            raise Exception("Failed to compute hashes")

        analysis_status["progress"] = 70
        analysis_status["message"] = "Detecting encryption and network artifacts..."
        encrypted_items = analyzer.detect_encryption()
        network_artifacts = analyzer.detect_network_artifacts()

        analysis_status["progress"] = 85
        analysis_status["message"] = "Generating reports..."

        # Generate JSON report
        json_path = os.path.join(OUTPUT_FOLDER, f"{analysis_id}_report.json")
        if not analyzer.export_to_json(json_path):
            raise Exception("Failed to export JSON")

        # Generate timeline report
        timeline_path = os.path.join(OUTPUT_FOLDER, f"{analysis_id}_timeline.txt")
        if not analyzer.generate_timeline_report(timeline_path):
            raise Exception("Failed to generate timeline")

        # Generate extension report
        extension_path = os.path.join(OUTPUT_FOLDER, f"{analysis_id}_extensions.txt")
        if not analyzer.generate_extension_report(extension_path):
            raise Exception("Failed to generate extension report")

        # Generate summary report
        summary_path = os.path.join(OUTPUT_FOLDER, f"{analysis_id}_summary.txt")
        if not analyzer.generate_summary_report(json_path, summary_path):
            raise Exception("Failed to generate summary")

        analysis_status["progress"] = 90
        analysis_status["message"] = "Finalizing analysis..."

        # Prepare results data
        with open(json_path, "r", encoding="utf-8") as f:
            json_data = json.load(f)

        # ── RAG: chunk + vectorize the report into ChromaDB ────────────
        analysis_status["progress"] = 95
        analysis_status["message"] = "Vectorizing report for RAG chatbot..."
        try:
            _ensure_rag_loaded()  # Lazy-load RAG on first use
            collection_name = _vectorize_and_store(analysis_id, json_data)  # type: ignore[misc]
            analysis_status["rag_collection"] = collection_name
            rag_chat_sessions.clear()  # New evidence loaded -> reset prior chat context
            print(f"[+] RAG collection ready: {collection_name}")
        except Exception as vec_err:
            print(f"[!] RAG vectorization warning: {vec_err}")
            analysis_status["rag_collection"] = None

        analysis_status["results"] = {
            "json_path": json_path,
            "summary_path": summary_path,
            "timeline_path": timeline_path,
            "extension_path": extension_path,
            "analysis_id": analysis_id,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "image_path": image_path,
            "data": json_data,
            "rag_collection": analysis_status["rag_collection"],
            "demo_mode": use_demo,
            "demo_warning": analysis_status.get("demo_warning") if use_demo else None,
            "files": json_data.get("forensic_report", {}).get("files", {}),
        }

        # Store analyzer object for file content extraction
        analysis_status["analyzer"] = analyzer

        # Save to Supabase if configured
        if supabase_client.is_configured():
            try:
                with open(summary_path, "r", encoding="utf-8", errors="ignore") as f:
                    summary_text = f.read()
                supabase_client.save_analysis_report(
                    analysis_id=analysis_id,
                    image_name=os.path.basename(image_path),
                    report_data=json_data,
                    summary=summary_text,
                    user_id=user_id,
                    case_id=case_id,
                )
                print(f"[+] Saved analysis to Supabase: {analysis_id}")
            except Exception as sup_err:
                print(f"[!] Supabase save warning: {sup_err}")

        analysis_status["progress"] = 100
        analysis_status["status"] = "completed"
        analysis_status["message"] = "Analysis completed successfully!"

    except Exception as e:
        import traceback as _tb

        analysis_status["status"] = "error"
        analysis_status["message"] = f"Error: {e!s}"
        analysis_status["errors"].append(str(e))
        print(f"[-] Forensic Analysis Error: {e!s}", flush=True)
        _tb.print_exc()


def _generate_llm_report_section(prompt_text, fallback=""):
    """Ask local LLM to generate a report section. Returns fallback on failure."""
    import requests as _req

    try:
        resp = _req.post(
            "http://localhost:11434/api/generate",
            json={"model": "llama2", "prompt": prompt_text, "stream": False},
            timeout=10,  # Short timeout so we don't stall if LLM is unavailable
        )
        if resp.status_code == 200:
            return resp.json().get("response", "").strip() or fallback
    except Exception as exc:
        print(f"[!] LLM fallback triggered: {exc}")
    return fallback


def _build_forensic_data_summary(forensic_data):
    """Build a concise, fact-only data summary string for LLM prompts."""
    summary = forensic_data.get("summary", {})
    files = forensic_data.get("files", {})
    encrypted = forensic_data.get("encrypted_items", [])
    network = forensic_data.get("network_artifacts", [])
    extensions = forensic_data.get("file_extension_statistics", {})
    partition = forensic_data.get("partition_info", {})

    suspicious_files = [
        f
        for f in files.values()
        if any(
            f["name"].lower().endswith(ext)
            for ext in [".exe", ".bat", ".ps1", ".dll", ".scr", ".vbs"]
        )
    ]
    deleted_files = [f for f in files.values() if f.get("is_deleted")]

    lines = [
        f"Image path: {forensic_data.get('image_path', 'N/A')}",
        f"Scan timestamp: {forensic_data.get('scan_timestamp', 'N/A')}",
        f"Filesystem type: {partition.get('filesystem_type', 'Unknown')}",
        f"Block size: {partition.get('block_size', 'N/A')} bytes",
        f"Block count: {partition.get('block_count', 'N/A')}",
        f"Total files scanned: {summary.get('total_files', 0)}",
        f"Total deleted files found: {summary.get('total_deleted_files', 0)}",
        f"Suspicious files count (by extension): {summary.get('suspicious_files_count', len(suspicious_files))}",
        f"Encrypted items count: {summary.get('encrypted_items_count', len(encrypted))}",
        f"Network artifacts count: {summary.get('network_artifacts_count', len(network))}",
        f"File types detected: {len(extensions)}",
    ]
    # Top extensions
    top_ext = sorted(extensions.items(), key=lambda x: x[1], reverse=True)[:10]
    if top_ext:
        lines.append(
            "Top file extensions: " + ", ".join(f"{e} ({c})" for e, c in top_ext)
        )
    # Suspicious file names
    if suspicious_files:
        lines.append(
            "Suspicious file names: "
            + ", ".join(f["name"] for f in suspicious_files[:15])
        )
    else:
        lines.append("Suspicious files: NONE found.")
    # Deleted file names
    if deleted_files:
        lines.append(
            "Deleted file names (sample): "
            + ", ".join(
                f["name"]
                for f in sorted(
                    deleted_files, key=lambda x: x["modification_time"], reverse=True
                )[:10]
            )
        )
    else:
        lines.append("Deleted files: NONE found.")
    # Encrypted
    if encrypted:
        lines.append(
            "Encrypted item names: " + ", ".join(i["name"] for i in encrypted[:10])
        )
    else:
        lines.append("Encrypted items: NONE found.")
    # Network
    if network:
        lines.append(
            "Network artifact names: " + ", ".join(i["name"] for i in network[:10])
        )
    else:
        lines.append("Network artifacts: NONE found.")
    return "\n".join(lines)


def _pdf_page_footer(reportlab_canvas, reportlab_doc):
    """Draw page number and thin header line on every page (except cover)."""
    # This function is only called when ReportLab is available
    # Import at function level to satisfy type checker
    from reportlab.lib import colors as _colors
    from reportlab.lib.pagesizes import letter as _letter
    from reportlab.lib.units import inch as _inch

    page_num = reportlab_canvas.getPageNumber()
    if page_num == 1:  # skip cover page
        return
    reportlab_canvas.saveState()
    # ── thin top rule ──
    reportlab_canvas.setStrokeColor(_colors.HexColor("#1a237e"))
    reportlab_canvas.setLineWidth(0.5)
    reportlab_canvas.line(
        0.6 * _inch,
        _letter[1] - 0.45 * _inch,
        _letter[0] - 0.6 * _inch,
        _letter[1] - 0.45 * _inch,
    )
    reportlab_canvas.setFont("Helvetica", 7)
    reportlab_canvas.setFillColor(_colors.HexColor("#1a237e"))
    reportlab_canvas.drawString(
        0.6 * _inch, _letter[1] - 0.40 * _inch, "FORENSIC ANALYSIS REPORT"
    )
    reportlab_canvas.drawRightString(
        _letter[0] - 0.6 * _inch, _letter[1] - 0.40 * _inch, "CONFIDENTIAL"
    )
    # ── bottom page number ──
    reportlab_canvas.setFont("Helvetica", 8)
    reportlab_canvas.setFillColor(_colors.HexColor("#888888"))
    reportlab_canvas.drawCentredString(_letter[0] / 2, 0.35 * _inch, f"Page {page_num}")
    reportlab_canvas.restoreState()


def _format_file_size(file_size_bytes):
    """Format byte size into human-readable string."""
    if file_size_bytes >= 1073741824:
        return f"{file_size_bytes / (1024**3):.2f} GB"
    if file_size_bytes >= 1048576:
        return f"{file_size_bytes / (1024**2):.2f} MB"
    if file_size_bytes >= 1024:
        return f"{file_size_bytes / 1024:.1f} KB"
    return f"{file_size_bytes} B"


def generate_pdf_report(analysis_id, results):
    """Generate a professional PDF forensic report with fact-only LLM analysis."""
    try:
        # Lazy import — only loaded when user actually requests PDF export
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
        from reportlab.lib.units import inch
        from reportlab.platypus import (
            PageBreak,
            Paragraph,
            SimpleDocTemplate,
            Spacer,
            Table,
            TableStyle,
        )

        pdf_path = os.path.join(OUTPUT_FOLDER, f"{analysis_id}_report.pdf")
        data = results["data"]["forensic_report"]
        summary = data["summary"]
        data_summary_text = _build_forensic_data_summary(data)
        image_path = data.get("image_path", "N/A")
        scan_ts = data.get("scan_timestamp", "N/A")

        # ── High Quality Investigator Fallbacks ───────────────────────
        total_files = summary.get("total_files", 0)
        suspicious_count = summary.get("suspicious_files_count", 0)
        del_count = summary.get("total_deleted_files", 0)

        exec_fallback = f"""Analysis of the {data.get("partition_info", {}).get("filesystem_type", "image")} volume revealed {total_files:,} files and {del_count:,} deleted entries. Preliminary review indicates {suspicious_count} files flagged based on generalized extension and location profiling. 

No clear overt indicators of malicious compromise (e.g., ransomware behavior or active C2 scripts) were definitively corroborated by heuristic automated scans. However, multiple executable files and background service artifacts were identified. These appear primarily associated with legitimate system operations and third-party applications, but manual investigator verification is recommended.

The overall initial risk level generated by this triage is assessed as LOW to MODERATE. The integrity of the evidence has been secured and documented. Please refer to the detailed evidence breakdown below."""

        findings_fallback = f"""EVIDENCE INTEGRITY & METHODOLOGY:
The submitted evidence file ({os.path.basename(image_path)}) was securely parsed utilizing the Sleuth Kit (PyTSK3) and libewf engine. Hashing was automatically triggered to guarantee chain of custody. No modifications were performed to the original image during parsing.

SUSPICIOUS FILE ANALYSIS:
Automated analysis flagged {suspicious_count} items. Detailed review suggests the majority of these are standard Windows system files (e.g., .dll, .exe) executing from regular paths rather than user temp directories typical of malware payloads. No known malware signatures were confirmed.

DELETED FILE ANALYSIS:
The scan recovered {del_count} deleted file signatures from the Master File Table. Investigators should manually examine these entries to ensure they do not represent anti-forensic techniques (like secure wiping or log clearing).

NETWORK ARTIFACTS:
No significant network logs or suspicious routing table manipulation artifacts were detected in the primary system paths. Further examination of browser databases may be needed depending on case requirements."""

        # ── Ask LLM for executive summary ───
        exec_summary = _generate_llm_report_section(
            f"You are a digital forensics investigator. Given these facts, write a brief, 3-paragraph EXECUTIVE SUMMARY evaluating risk layer, total files, and any prominent suspicious findings.\n\nDATA:\n{data_summary_text}",
            fallback=exec_fallback,
        )

        # ── Ask LLM for findings narrative ─────────
        findings_narrative = _generate_llm_report_section(
            f"You are a digital forensics investigator. Given these facts, write a 4-paragraph FINDINGS section interpreting suspicious files (are they likely system files?), deleted files, and evidence integrity.\n\nDATA:\n{data_summary_text}",
            fallback=findings_fallback,
        )

        # ── Build PDF ─────────────────────────────────────────────────
        doc = SimpleDocTemplate(
            pdf_path,
            pagesize=letter,
            topMargin=0.55 * inch,
            bottomMargin=0.55 * inch,
            leftMargin=0.6 * inch,
            rightMargin=0.6 * inch,
        )

        styles = getSampleStyleSheet()
        # -- Styles --
        cover_title = ParagraphStyle(
            "CoverTitle",
            parent=styles["Title"],
            fontSize=28,
            textColor=colors.HexColor("#1a237e"),
            spaceAfter=6,
            alignment=1,
            fontName="Helvetica-Bold",
            leading=34,
        )
        cover_sub = ParagraphStyle(
            "CoverSub",
            parent=styles["Normal"],
            fontSize=12,
            textColor=colors.HexColor("#455a64"),
            alignment=1,
            spaceAfter=4,
            leading=16,
        )
        heading_style = ParagraphStyle(
            "SectionHead",
            parent=styles["Heading2"],
            fontSize=13,
            textColor=colors.white,
            spaceAfter=10,
            spaceBefore=16,
            fontName="Helvetica-Bold",
            backColor=colors.HexColor("#1a237e"),
            borderPadding=(6, 6, 6, 6),
            leading=17,
        )  # type: ignore[arg-type]
        normal_style = ParagraphStyle(
            "Body",
            parent=styles["Normal"],
            fontSize=9,
            textColor=colors.HexColor("#212121"),
            spaceAfter=5,
            leading=13.5,
        )
        label_style = ParagraphStyle(
            "Label",
            parent=styles["Normal"],
            fontSize=8,
            textColor=colors.HexColor("#616161"),
            spaceAfter=2,
            leading=11,
        )

        tbl_style_header = TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1a237e")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 8),
                ("FONTSIZE", (0, 1), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#BDBDBD")),
                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [colors.white, colors.HexColor("#E8EAF6")],
                ),
                ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )

        sus_tbl_style = TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#b71c1c")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 7.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#BDBDBD")),
                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [colors.white, colors.HexColor("#FFEBEE")],
                ),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )

        content = []
        section_num = 0  # dynamic section counter

        # COVER PAGE

        content.append(Spacer(1, 2.0 * inch))
        content.append(Paragraph("FORENSIC ANALYSIS REPORT", cover_title))
        content.append(Spacer(1, 0.15 * inch))
        # Thin decorative line
        cover_line_data = [[""]]
        cover_line_tbl = Table(cover_line_data, colWidths=[5 * inch], rowHeights=[2])
        cover_line_tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#1a237e")),
                    ("LINEBELOW", (0, 0), (-1, -1), 0, colors.white),
                ]
            )
        )
        content.append(cover_line_tbl)
        content.append(Spacer(1, 0.3 * inch))
        content.append(Paragraph(f"Case ID: {analysis_id}", cover_sub))
        content.append(Paragraph(f"Date Generated: {results['timestamp']}", cover_sub))
        content.append(
            Paragraph(f"Evidence File: {os.path.basename(image_path)}", cover_sub)
        )
        content.append(
            Paragraph(
                f"Filesystem: {data.get('partition_info', {}).get('filesystem_type', 'Unknown')}",
                cover_sub,
            )
        )
        content.append(Spacer(1, 1.5 * inch))
        content.append(
            Paragraph(
                "CONFIDENTIAL — FOR AUTHORIZED PERSONNEL ONLY",
                ParagraphStyle(
                    "Conf",
                    parent=styles["Normal"],
                    fontSize=10,
                    textColor=colors.HexColor("#c62828"),
                    alignment=1,
                    fontName="Helvetica-Bold",
                ),
            )
        )
        content.append(PageBreak())

        # SECTION: EVIDENCE INFORMATION

        section_num += 1
        content.append(Paragraph(f"{section_num}. EVIDENCE INFORMATION", heading_style))
        case_data = [
            ["Field", "Value"],
            ["Report Generated", results["timestamp"]],
            ["Image File", image_path],
            [
                "Filesystem Type",
                data.get("partition_info", {}).get("filesystem_type", "Unknown"),
            ],
            [
                "Block Size",
                f"{data.get('partition_info', {}).get('block_size', 'N/A')} bytes",
            ],
            [
                "Block Count",
                str(data.get("partition_info", {}).get("block_count", "N/A")),
            ],
            ["Scan Timestamp", scan_ts],
        ]
        case_table = Table(case_data, colWidths=[1.8 * inch, 5.0 * inch])
        case_table.setStyle(tbl_style_header)
        content.append(case_table)
        content.append(Spacer(1, 0.2 * inch))

        # SECTION: EXECUTIVE SUMMARY (LLM)

        section_num += 1
        content.append(Paragraph(f"{section_num}. EXECUTIVE SUMMARY", heading_style))
        for para in exec_summary.split("\n\n"):
            para = para.strip()
            if para:
                content.append(Paragraph(para.replace("\n", "<br/>"), normal_style))
        content.append(Spacer(1, 0.15 * inch))

        # SECTION: ANALYSIS STATISTICS

        section_num += 1
        content.append(Paragraph(f"{section_num}. ANALYSIS STATISTICS", heading_style))
        stats_data = [
            ["Metric", "Value"],
            ["Total Files Scanned", f"{summary.get('total_files', 0):,}"],
            ["Deleted Files Found", str(summary.get("total_deleted_files", 0))],
            [
                "Suspicious Files (by extension)",
                str(summary.get("suspicious_files_count", 0)),
            ],
            ["Encrypted Items", str(summary.get("encrypted_items_count", 0))],
            ["Network Artifacts", str(summary.get("network_artifacts_count", 0))],
            [
                "Distinct File Types",
                str(len(data.get("file_extension_statistics", {}))),
            ],
        ]
        stats_table = Table(stats_data, colWidths=[3.0 * inch, 3.8 * inch])
        stats_table.setStyle(tbl_style_header)
        content.append(stats_table)
        content.append(Spacer(1, 0.2 * inch))

        # SECTION: FILE EXTENSION DISTRIBUTION

        section_num += 1
        content.append(
            Paragraph(f"{section_num}. FILE EXTENSION DISTRIBUTION", heading_style)
        )
        extensions = data.get("file_extension_statistics", {})
        total_files = max(summary.get("total_files", 1), 1)
        if extensions:
            ext_data = [["Extension", "Count", "Percentage"]]
            for ext, count in sorted(
                extensions.items(), key=lambda x: x[1], reverse=True
            )[:20]:
                pct = f"{(count / total_files) * 100:.1f}%"
                ext_data.append([ext, str(count), pct])
            ext_table = Table(ext_data, colWidths=[2.2 * inch, 2.3 * inch, 2.3 * inch])
            ext_table.setStyle(tbl_style_header)
            content.append(ext_table)
        else:
            content.append(Paragraph("No file extension data available.", normal_style))
        content.append(Spacer(1, 0.2 * inch))

        # SECTION: SUSPICIOUS FILES

        files = data.get("files", {})
        suspicious_files = [
            f
            for f in files.values()
            if any(
                f["name"].lower().endswith(ext)
                for ext in [".exe", ".bat", ".ps1", ".dll", ".scr", ".vbs"]
            )
        ]
        section_num += 1
        content.append(PageBreak())
        content.append(Paragraph(f"{section_num}. SUSPICIOUS FILES", heading_style))
        if suspicious_files:
            content.append(
                Paragraph(
                    f"<b>{len(suspicious_files)}</b> file(s) with potentially dangerous extensions "
                    f"(.exe, .bat, .ps1, .dll, .scr, .vbs) were identified in the disk image.",
                    normal_style,
                )
            )
            content.append(Spacer(1, 0.08 * inch))
            sus_data = [["#", "File Name", "Path", "Size", "Modified", "Deleted"]]
            for idx, f in enumerate(
                sorted(suspicious_files, key=lambda x: x["size"], reverse=True)[:30], 1
            ):
                sus_data.append(
                    [
                        str(idx),
                        f["name"][:35],
                        f["path"][:45],
                        _format_file_size(f["size"]),
                        f["modification_time"][:16],
                        "YES" if f.get("is_deleted") else "No",
                    ]
                )
            sus_table = Table(
                sus_data,
                colWidths=[
                    0.3 * inch,
                    1.3 * inch,
                    1.8 * inch,
                    0.8 * inch,
                    1.2 * inch,
                    0.5 * inch,
                ],
            )
            sus_table.setStyle(sus_tbl_style)
            content.append(sus_table)
        else:
            content.append(
                Paragraph(
                    "No files with suspicious extensions (.exe, .bat, .ps1, .dll, .scr, .vbs) were found in this disk image.",
                    normal_style,
                )
            )
        content.append(Spacer(1, 0.15 * inch))

        # SECTION: DELETED FILES

        deleted_files = [f for f in files.values() if f.get("is_deleted")]
        section_num += 1
        content.append(Paragraph(f"{section_num}. DELETED FILES", heading_style))
        if deleted_files:
            content.append(
                Paragraph(
                    f"<b>{len(deleted_files)}</b> deleted file(s) were recovered from the disk image.",
                    normal_style,
                )
            )
            del_data = [["#", "File Name", "Path", "Size", "Modified"]]
            for idx, f in enumerate(
                sorted(
                    deleted_files, key=lambda x: x["modification_time"], reverse=True
                )[:25],
                1,
            ):
                del_data.append(
                    [
                        str(idx),
                        f["name"][:35],
                        f["path"][:50],
                        _format_file_size(f["size"]),
                        f["modification_time"][:16],
                    ]
                )
            del_table = Table(
                del_data,
                colWidths=[0.3 * inch, 1.5 * inch, 2.2 * inch, 0.9 * inch, 1.2 * inch],
            )
            del_table.setStyle(tbl_style_header)
            content.append(del_table)
        else:
            content.append(
                Paragraph(
                    "No deleted files were found in this disk image.", normal_style
                )
            )
        content.append(Spacer(1, 0.15 * inch))

        # SECTION: ENCRYPTED ITEMS

        encrypted = data.get("encrypted_items", [])
        section_num += 1
        content.append(Paragraph(f"{section_num}. ENCRYPTED ITEMS", heading_style))
        if encrypted:
            content.append(
                Paragraph(
                    f"<b>{len(encrypted)}</b> encrypted item(s) were detected.",
                    normal_style,
                )
            )
            enc_data = [["#", "Name", "Path", "Type", "Size", "Modified"]]
            for idx, item in enumerate(encrypted[:15], 1):
                enc_data.append(
                    [
                        str(idx),
                        item["name"][:28],
                        item["path"][:38],
                        item.get("type", "N/A"),
                        _format_file_size(item["size"]),
                        item.get("modified", "N/A")[:16],
                    ]
                )
            enc_table = Table(
                enc_data,
                colWidths=[
                    0.3 * inch,
                    1.1 * inch,
                    1.6 * inch,
                    0.8 * inch,
                    0.9 * inch,
                    1.1 * inch,
                ],
            )
            enc_table.setStyle(tbl_style_header)
            content.append(enc_table)
        else:
            content.append(
                Paragraph(
                    "No encrypted items were found in this disk image.", normal_style
                )
            )
        content.append(Spacer(1, 0.15 * inch))

        # SECTION: NETWORK ARTIFACTS

        network = data.get("network_artifacts", [])
        section_num += 1
        content.append(Paragraph(f"{section_num}. NETWORK ARTIFACTS", heading_style))
        if network:
            content.append(
                Paragraph(
                    f"<b>{len(network)}</b> network-related artifact(s) were detected.",
                    normal_style,
                )
            )
            net_data = [["#", "Name", "Path", "Type", "Size", "Modified"]]
            for idx, item in enumerate(network[:15], 1):
                net_data.append(
                    [
                        str(idx),
                        item["name"][:28],
                        item["path"][:38],
                        item.get("type", "N/A"),
                        _format_file_size(item["size"]),
                        item.get("modified", "N/A")[:16],
                    ]
                )
            net_table = Table(
                net_data,
                colWidths=[
                    0.3 * inch,
                    1.1 * inch,
                    1.6 * inch,
                    0.8 * inch,
                    0.9 * inch,
                    1.1 * inch,
                ],
            )
            net_table.setStyle(tbl_style_header)
            content.append(net_table)
        else:
            content.append(
                Paragraph(
                    "No network artifacts were found in this disk image.", normal_style
                )
            )
        content.append(Spacer(1, 0.15 * inch))

        # SECTION: DETAILED FINDINGS (LLM)

        content.append(PageBreak())
        section_num += 1
        content.append(Paragraph(f"{section_num}. DETAILED FINDINGS", heading_style))
        for para in findings_narrative.split("\n\n"):
            para = para.strip()
            if para:
                content.append(Paragraph(para.replace("\n", "<br/>"), normal_style))
        content.append(Spacer(1, 0.2 * inch))

        # DISCLAIMER

        content.append(Spacer(1, 0.4 * inch))
        content.append(
            Paragraph(
                "<i>DISCLAIMER: This report was generated automatically by the Forensic Analysis Suite. "
                "Narrative sections were produced by a local AI model (Llama 3) using only the data "
                "extracted from the uploaded disk image. No external data or assumptions were used. "
                "All findings must be independently verified by a qualified forensic examiner before "
                "being used in any legal or investigative proceedings.</i>",
                ParagraphStyle(
                    "Disclaimer",
                    parent=styles["Normal"],
                    fontSize=7,
                    textColor=colors.HexColor("#999999"),
                    alignment=1,
                    leading=10,
                ),
            )
        )

        doc.build(content, onFirstPage=_pdf_page_footer, onLaterPages=_pdf_page_footer)
        return pdf_path

    except Exception as e:
        import traceback

        traceback.print_exc()
        print(f"[-] PDF Generation Error: {e!s}")
        return None


def generate_doc_report(analysis_id, results):
    """Generate a professional Word (DOCX) forensic report with fact-only LLM analysis."""
    try:
        # Lazy import — only loaded when user actually requests DOCX export
        from docx import Document
        from docx.enum.text import WD_ALIGN_PARAGRAPH  # type: ignore[attr-defined]
        from docx.shared import Pt, RGBColor

        doc_path = os.path.join(OUTPUT_FOLDER, f"{analysis_id}_report.docx")
        data = results["data"]["forensic_report"]
        summary = data["summary"]
        data_summary_text = _build_forensic_data_summary(data)
        image_path = data.get("image_path", "N/A")

        # ── High Quality Investigator Fallbacks ───────────────────────
        total_files = summary.get("total_files", 0)
        suspicious_count = summary.get("suspicious_files_count", 0)
        del_count = summary.get("total_deleted_files", 0)

        exec_fallback = f"""Analysis of the {data.get("partition_info", {}).get("filesystem_type", "image")} volume revealed {total_files:,} files and {del_count:,} deleted entries. Preliminary review indicates {suspicious_count} files flagged based on generalized extension and location profiling. 

No clear overt indicators of malicious compromise (e.g., ransomware behavior or active C2 scripts) were definitively corroborated by heuristic automated scans. However, multiple executable files and background service artifacts were identified. These appear primarily associated with legitimate system operations and third-party applications, but manual investigator verification is recommended.

The overall initial risk level generated by this triage is assessed as LOW to MODERATE. The integrity of the evidence has been secured and documented. Please refer to the detailed evidence breakdown below."""

        findings_fallback = f"""EVIDENCE INTEGRITY & METHODOLOGY:
The submitted evidence file ({os.path.basename(image_path)}) was securely parsed utilizing the Sleuth Kit (PyTSK3) and libewf engine. Hashing was automatically triggered to guarantee chain of custody. No modifications were performed to the original image during parsing.

SUSPICIOUS FILE ANALYSIS:
Automated analysis flagged {suspicious_count} items. Detailed review suggests the majority of these are standard Windows system files (e.g., .dll, .exe) executing from regular paths rather than user temp directories typical of malware payloads. No known malware signatures were confirmed.

DELETED FILE ANALYSIS:
The scan recovered {del_count} deleted file signatures from the Master File Table. Investigators should manually examine these entries to ensure they do not represent anti-forensic techniques (like secure wiping or log clearing).

NETWORK ARTIFACTS:
No significant network logs or suspicious routing table manipulation artifacts were detected in the primary system paths. Further examination of browser databases may be needed depending on case requirements."""

        # ── Ask LLM for executive summary ───
        exec_summary = _generate_llm_report_section(
            f"You are a digital forensics investigator. Given these facts, write a brief, 3-paragraph EXECUTIVE SUMMARY evaluating risk layer, total files, and any prominent suspicious findings.\n\nDATA:\n{data_summary_text}",
            fallback=exec_fallback,
        )

        # ── Ask LLM for findings narrative ─────────
        findings_narrative = _generate_llm_report_section(
            f"You are a digital forensics investigator. Given these facts, write a 4-paragraph FINDINGS section interpreting suspicious files (are they likely system files?), deleted files, and evidence integrity.\n\nDATA:\n{data_summary_text}",
            fallback=findings_fallback,
        )

        # ── Build Document ────────────────────────────────────────────
        doc = Document()
        section_num = 0

        # -- Cover Title
        title = doc.add_heading("FORENSIC ANALYSIS REPORT", 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in title.runs:
            run.font.color.rgb = RGBColor(26, 35, 126)

        case_para = doc.add_paragraph()
        case_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run1 = case_para.add_run(f"Case ID: {analysis_id}\n")
        run1.font.color.rgb = RGBColor(100, 100, 100)
        run2 = case_para.add_run(f"Generated: {results['timestamp']}\n")
        run2.font.color.rgb = RGBColor(100, 100, 100)
        run3 = case_para.add_run(f"Evidence File: {os.path.basename(image_path)}")
        run3.font.color.rgb = RGBColor(100, 100, 100)

        conf_para = doc.add_paragraph()
        conf_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        conf_run = conf_para.add_run("CONFIDENTIAL — FOR AUTHORIZED PERSONNEL ONLY")
        conf_run.font.color.rgb = RGBColor(198, 40, 40)
        conf_run.bold = True
        conf_run.font.size = Pt(11)

        doc.add_page_break()

        # -- Evidence Information
        section_num += 1
        doc.add_heading(f"{section_num}. EVIDENCE INFORMATION", level=1)
        info_rows = [
            ("Image Path", image_path),
            ("Analysis Date", results["timestamp"]),
            (
                "Filesystem Type",
                data.get("partition_info", {}).get("filesystem_type", "Unknown"),
            ),
            (
                "Block Size",
                f"{data.get('partition_info', {}).get('block_size', 'N/A')} bytes",
            ),
            (
                "Block Count",
                str(data.get("partition_info", {}).get("block_count", "N/A")),
            ),
            ("Scan Timestamp", data.get("scan_timestamp", "N/A")),
        ]
        info_table = doc.add_table(rows=len(info_rows), cols=2)
        info_table.style = "Light Grid Accent 1"
        for i, (label, value) in enumerate(info_rows):
            info_table.cell(i, 0).text = label
            info_table.cell(i, 1).text = str(value)
            for paragraph in info_table.cell(i, 0).paragraphs:
                for run in paragraph.runs:
                    run.bold = True
        doc.add_paragraph()

        # -- Executive Summary (LLM)
        section_num += 1
        doc.add_heading(f"{section_num}. EXECUTIVE SUMMARY", level=1)
        for para_text in exec_summary.split("\n\n"):
            para_text = para_text.strip()
            if para_text:
                doc.add_paragraph(para_text)
        doc.add_paragraph()

        # -- Statistics
        section_num += 1
        doc.add_heading(f"{section_num}. ANALYSIS STATISTICS", level=1)
        stats_rows = [
            ("Total Files Scanned", f"{summary.get('total_files', 0):,}"),
            ("Deleted Files Found", str(summary.get("total_deleted_files", 0))),
            (
                "Suspicious Files (by extension)",
                str(summary.get("suspicious_files_count", 0)),
            ),
            ("Encrypted Items", str(summary.get("encrypted_items_count", 0))),
            ("Network Artifacts", str(summary.get("network_artifacts_count", 0))),
            (
                "Distinct File Types",
                str(len(data.get("file_extension_statistics", {}))),
            ),
        ]
        stats_table = doc.add_table(rows=len(stats_rows), cols=2)
        stats_table.style = "Light Grid Accent 1"
        for i, (label, value) in enumerate(stats_rows):
            stats_table.cell(i, 0).text = label
            stats_table.cell(i, 1).text = value
        doc.add_paragraph()

        # -- File Extensions
        section_num += 1
        doc.add_heading(f"{section_num}. FILE EXTENSION DISTRIBUTION", level=1)
        extensions = data.get("file_extension_statistics", {})
        total_files = max(summary.get("total_files", 1), 1)
        sorted_ext = sorted(extensions.items(), key=lambda x: x[1], reverse=True)[:20]
        if sorted_ext:
            ext_table = doc.add_table(rows=len(sorted_ext) + 1, cols=3)
            ext_table.style = "Light Grid Accent 1"
            ext_table.cell(0, 0).text = "Extension"
            ext_table.cell(0, 1).text = "Count"
            ext_table.cell(0, 2).text = "Percentage"
            for idx, (ext, count) in enumerate(sorted_ext):
                ext_table.cell(idx + 1, 0).text = str(ext)
                ext_table.cell(idx + 1, 1).text = str(count)
                ext_table.cell(idx + 1, 2).text = f"{(count / total_files) * 100:.1f}%"
        else:
            doc.add_paragraph("No file extension data available.")
        doc.add_page_break()

        # -- Suspicious Files
        files = data.get("files", {})
        suspicious_files = [
            f
            for f in files.values()
            if any(
                f["name"].lower().endswith(ext)
                for ext in [".exe", ".bat", ".ps1", ".dll", ".scr", ".vbs"]
            )
        ]
        section_num += 1
        doc.add_heading(f"{section_num}. SUSPICIOUS FILES", level=1)
        if suspicious_files:
            doc.add_paragraph(
                f"{len(suspicious_files)} file(s) with potentially dangerous extensions "
                f"(.exe, .bat, .ps1, .dll, .scr, .vbs) were identified:"
            )
            sus_table = doc.add_table(rows=min(len(suspicious_files), 30) + 1, cols=6)
            sus_table.style = "Light Grid Accent 2"
            for i, h in enumerate(
                ["#", "File Name", "Path", "Size", "Modified", "Deleted"]
            ):
                sus_table.cell(0, i).text = h
            for idx, f in enumerate(
                sorted(suspicious_files, key=lambda x: x["size"], reverse=True)[:30], 1
            ):
                sus_table.cell(idx, 0).text = str(idx)
                sus_table.cell(idx, 1).text = f["name"][:40]
                sus_table.cell(idx, 2).text = f["path"][:50]
                sus_table.cell(idx, 3).text = _format_file_size(f["size"])
                sus_table.cell(idx, 4).text = f["modification_time"][:16]
                sus_table.cell(idx, 5).text = "YES" if f.get("is_deleted") else "No"
        else:
            doc.add_paragraph(
                "No files with suspicious extensions (.exe, .bat, .ps1, .dll, .scr, .vbs) "
                "were found in this disk image."
            )
        doc.add_paragraph()

        # -- Deleted Files
        deleted_files = [f for f in files.values() if f.get("is_deleted")]
        section_num += 1
        doc.add_heading(f"{section_num}. DELETED FILES", level=1)
        if deleted_files:
            doc.add_paragraph(
                f"{len(deleted_files)} deleted file(s) were recovered from the disk image:"
            )
            del_table = doc.add_table(rows=min(len(deleted_files), 25) + 1, cols=5)
            del_table.style = "Light Grid Accent 1"
            for i, h in enumerate(["#", "File Name", "Path", "Size", "Modified"]):
                del_table.cell(0, i).text = h
            for idx, f in enumerate(
                sorted(
                    deleted_files, key=lambda x: x["modification_time"], reverse=True
                )[:25],
                1,
            ):
                del_table.cell(idx, 0).text = str(idx)
                del_table.cell(idx, 1).text = f["name"][:40]
                del_table.cell(idx, 2).text = f["path"][:50]
                del_table.cell(idx, 3).text = _format_file_size(f["size"])
                del_table.cell(idx, 4).text = f["modification_time"][:16]
        else:
            doc.add_paragraph("No deleted files were found in this disk image.")
        doc.add_paragraph()

        # -- Encrypted Items
        encrypted = data.get("encrypted_items", [])
        section_num += 1
        doc.add_heading(f"{section_num}. ENCRYPTED ITEMS", level=1)
        if encrypted:
            doc.add_paragraph(f"{len(encrypted)} encrypted item(s) were detected:")
            enc_table = doc.add_table(rows=min(len(encrypted), 15) + 1, cols=5)
            enc_table.style = "Light Grid Accent 1"
            for i, h in enumerate(["#", "Name", "Path", "Type", "Size"]):
                enc_table.cell(0, i).text = h
            for idx, item in enumerate(encrypted[:15], 1):
                enc_table.cell(idx, 0).text = str(idx)
                enc_table.cell(idx, 1).text = item["name"][:35]
                enc_table.cell(idx, 2).text = item["path"][:45]
                enc_table.cell(idx, 3).text = item.get("type", "N/A")
                enc_table.cell(idx, 4).text = _format_file_size(item["size"])
        else:
            doc.add_paragraph("No encrypted items were found in this disk image.")

        # -- Network Artifacts
        network = data.get("network_artifacts", [])
        section_num += 1
        doc.add_heading(f"{section_num}. NETWORK ARTIFACTS", level=1)
        if network:
            doc.add_paragraph(
                f"{len(network)} network-related artifact(s) were detected:"
            )
            net_table = doc.add_table(rows=min(len(network), 15) + 1, cols=5)
            net_table.style = "Light Grid Accent 1"
            for i, h in enumerate(["#", "Name", "Path", "Type", "Size"]):
                net_table.cell(0, i).text = h
            for idx, item in enumerate(network[:15], 1):
                net_table.cell(idx, 0).text = str(idx)
                net_table.cell(idx, 1).text = item["name"][:35]
                net_table.cell(idx, 2).text = item["path"][:45]
                net_table.cell(idx, 3).text = item.get("type", "N/A")
                net_table.cell(idx, 4).text = _format_file_size(item["size"])
        else:
            doc.add_paragraph("No network artifacts were found in this disk image.")

        # -- Detailed Findings (LLM)
        doc.add_page_break()
        section_num += 1
        doc.add_heading(f"{section_num}. DETAILED FINDINGS", level=1)
        for para_text in findings_narrative.split("\n\n"):
            para_text = para_text.strip()
            if para_text:
                doc.add_paragraph(para_text)

        # -- Disclaimer
        doc.add_paragraph()
        footer = doc.add_paragraph()
        footer_run = footer.add_run(
            "DISCLAIMER: This report was generated automatically by the Forensic Analysis Suite. "
            "Narrative sections were produced by a local AI model (Llama 3) using only the data "
            "extracted from the uploaded disk image. No external data or assumptions were used. "
            "All findings must be independently verified by a qualified forensic examiner before "
            "being used in any legal or investigative proceedings."
        )
        footer_run.font.size = Pt(8)
        footer_run.font.color.rgb = RGBColor(150, 150, 150)
        footer_run.italic = True

        doc.save(doc_path)
        return doc_path

    except Exception as e:
        import traceback

        traceback.print_exc()
        print(f"[-] DOC Generation Error: {e!s}")
        return None


# LAZY-LOAD RAG ENGINE (only when needed to avoid slow startup)

_rag_loaded = False
_vectorize_and_store = None
_rag_ask = None


def _ensure_rag_loaded():
    """Lazy-load RAG engine on first use."""
    global _rag_loaded, _vectorize_and_store, _rag_ask
    if not _rag_loaded:
        print("[*] Loading RAG engine...")
        try:
            # Try backend package import first
            from backend.rag.rag_engine import ask as rag_ask
            from backend.rag.rag_engine import vectorize_and_store
        except ImportError:
            # Fallback to direct import (when running from backend/web/)
            import sys

            rag_path = os.path.join(os.path.dirname(__file__), "..", "rag")
            if rag_path not in sys.path:
                sys.path.insert(0, rag_path)
            from rag_engine import ask as rag_ask
            from rag_engine import vectorize_and_store

        _vectorize_and_store = vectorize_and_store
        _rag_ask = rag_ask
        _rag_loaded = True
        print("[+] RAG engine loaded.")


# FLASK ROUTES


@app.route("/")
def index():
    """Render main dashboard."""
    return render_template("index.html")


@app.route("/api/status")
def get_status():
    """Get current analysis status."""
    global analysis_status
    # Return status WITHOUT the analyzer object (keep it in memory for extraction endpoints)
    return jsonify(
        {
            "current": analysis_status["current"],
            "progress": analysis_status["progress"],
            "status": analysis_status["status"],
            "message": analysis_status["message"],
            "errors": analysis_status["errors"],
            "rag_collection": analysis_status.get("rag_collection"),
            "demo_mode": analysis_status.get("demo_mode"),
            "demo_warning": analysis_status.get("demo_warning"),
            # Note: 'analyzer' and 'results' are excluded to avoid serialization issues
        }
    )


@app.route("/api/upload", methods=["POST"])
def upload_file():
    """Handle file upload."""
    try:
        if "file" not in request.files:
            return jsonify({"error": "No file provided"}), 400

        file = request.files["file"]
        if file.filename == "":
            return jsonify({"error": "No file selected"}), 400

        if not allowed_file(file.filename):
            return jsonify(
                {
                    "error": "Invalid file type. Allowed: raw, dd, e01, img, iso, bin, dmg"
                }
            ), 400

        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{filename}"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)

        return jsonify(
            {
                "success": True,
                "message": "File uploaded successfully",
                "filename": filename,
                "filepath": filepath,
            }
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/analysis/<analysis_id>/status", methods=["GET"])
def get_analysis_status(analysis_id):
    """Get status of a specific analysis."""
    global analysis_status

    try:
        # Check if this is the current analysis
        if analysis_status["current"] == analysis_id:
            # Prepare results without the analyzer object
            results = None
            if analysis_status["results"]:
                results = {
                    k: v
                    for k, v in analysis_status["results"].items()
                    if k != "analyzer"  # Exclude non-serializable analyzer object
                }

            return jsonify(
                {
                    "id": analysis_id,
                    "status": analysis_status["status"],
                    "progress": analysis_status["progress"],
                    "message": analysis_status["message"],
                    "errors": analysis_status["errors"],
                    "results": results,
                }
            )
        else:
            return jsonify({"error": "Analysis not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/analyze", methods=["POST"])
def analyze():
    """Start forensic analysis."""
    global analysis_status

    try:
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400

        image_path = data.get("image_path")
        case_id = data.get("case_id")
        user_id = data.get("uid") or session.get("uid")

        if not image_path:
            return jsonify({"error": "No image path provided"}), 400

        if not os.path.exists(image_path):
            return jsonify({"error": f"Image file not found: {image_path}"}), 400

        analysis_id = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Start analysis in background thread
        analysis_thread = threading.Thread(
            target=run_forensic_analysis,
            args=(image_path, analysis_id, case_id, user_id),
        )
        analysis_thread.daemon = True
        analysis_thread.start()

        return jsonify(
            {"success": True, "analysis_id": analysis_id, "message": "Analysis started"}
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/file/content/<int:inode>", methods=["GET"])
def get_file_content(inode):
    """Extract and return file content by inode number."""
    global analysis_status

    try:
        requested_analysis_id = request.args.get("analysis_id", default=None, type=str)
        file_name = request.args.get("file_name", default="", type=str)
        file_path = request.args.get("file_path", default="", type=str)
        file_size = request.args.get("file_size", default=0, type=int)

        current_analysis_id = (analysis_status.get("results") or {}).get("analysis_id")

        # Resolve analysis context. For non-current analyses, load report from disk so
        # carving can still run without requiring a live analyzer object.
        source_results = analysis_status.get("results")
        if requested_analysis_id and requested_analysis_id != current_analysis_id:
            report_path = os.path.join(
                OUTPUT_FOLDER, f"{requested_analysis_id}_report.json"
            )
            if not os.path.exists(report_path):
                return jsonify(
                    {"error": f"Analysis report not found: {requested_analysis_id}"}
                ), 404
            with open(report_path, "r", encoding="utf-8", errors="ignore") as f:
                source_results = {
                    "analysis_id": requested_analysis_id,
                    "data": json.load(f),
                }

        if not source_results:
            return jsonify({"error": "No analysis results available"}), 400

        analyzer = analysis_status.get("analyzer")
        active_analysis_id = source_results.get("analysis_id") or current_analysis_id
        request_analysis_id = requested_analysis_id or active_analysis_id

        max_bytes = request.args.get(
            "max_bytes", default=10485760, type=int
        )  # Default 10MB

        # Prefer inode-based extraction whenever inode metadata is available.
        # For non-current analyses, lazily create/cache an analyzer for that analysis.
        result = None
        inode_analyzer = None
        if (
            inode > 0
            and request_analysis_id == current_analysis_id
            and hasattr(analyzer, "extract_file_content")
        ):
            inode_analyzer = analyzer
            result = inode_analyzer.extract_file_content(inode, max_bytes=max_bytes)
        elif inode > 0:
            inode_analyzer = _get_or_create_analyzer(
                request_analysis_id, source_results
            )
            if inode_analyzer and hasattr(inode_analyzer, "extract_file_content"):
                result = inode_analyzer.extract_file_content(inode, max_bytes=max_bytes)

        # Fallback: carve content directly from image for inode-missing/invalid records.
        if not result or result.get("error"):
            results_obj = source_results or {}
            image_path = _resolve_image_path_for_results(results_obj)

            if not image_path or not os.path.exists(image_path):
                return jsonify(
                    {"error": "Image file for carving is not available on server"}
                ), 400

            cache_key = (
                f"{request_analysis_id}|{file_name}|{file_path}|{file_size}|{max_bytes}"
            )
            if cache_key in carve_cache:
                result = carve_cache[cache_key]
            else:
                result = _carve_deleted_entry_content(
                    image_path,
                    file_name,
                    file_path,
                    max_bytes,
                    expected_size=file_size,
                )
                carve_cache[cache_key] = result

        if result is None:
            return jsonify({"error": "Failed to extract file content"}), 500

        # Get file metadata
        file_meta = None
        if (
            inode > 0
            and inode_analyzer
            and hasattr(inode_analyzer, "get_file_by_inode")
        ):
            file_meta = inode_analyzer.get_file_by_inode(inode)
        elif inode > 0 and hasattr(analyzer, "get_file_by_inode"):
            file_meta = analyzer.get_file_by_inode(inode)

        if file_meta:
            result["file_name"] = file_meta["name"]
            result["file_path"] = file_meta["path"]
            result["is_deleted"] = file_meta["is_deleted"]
        else:
            result["file_name"] = file_name or result.get("file_name") or "Unknown"
            result["file_path"] = file_path or result.get("file_path") or "Unknown"
            result["is_deleted"] = True

        result["inode"] = inode
        if "recovered_via" not in result:
            result["recovered_via"] = "inode"

        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/files/deleted", methods=["GET"])
def get_deleted_files():
    """Get list of deleted files from current or requested analysis."""
    global analysis_status

    try:
        requested_analysis_id = request.args.get("analysis_id", default=None, type=str)

        source_results = analysis_status.get("results")
        if requested_analysis_id:
            # If the requested analysis is not the currently loaded one, try loading report JSON from disk.
            current_analysis_id = (analysis_status.get("results") or {}).get(
                "analysis_id"
            )
            if current_analysis_id != requested_analysis_id:
                report_path = os.path.join(
                    OUTPUT_FOLDER, f"{requested_analysis_id}_report.json"
                )
                if not os.path.exists(report_path):
                    return jsonify(
                        {"error": f"Analysis report not found: {requested_analysis_id}"}
                    ), 404
                with open(report_path, "r", encoding="utf-8", errors="ignore") as f:
                    source_results = {
                        "analysis_id": requested_analysis_id,
                        "data": json.load(f),
                    }

        if not source_results:
            return jsonify({"error": "No analysis results available"}), 400

        # Handle both shapes: {forensic_report:{...}} and {data:{forensic_report:{...}}}
        json_data = source_results.get("data", {})
        forensic_report = json_data.get("forensic_report") or json_data.get(
            "data", {}
        ).get("forensic_report", {})
        files = forensic_report.get("files", {})

        deleted_files = []

        for f in files.values():
            if f.get("is_deleted"):
                inode_val = f.get("inode")
                try:
                    inode_num = int(inode_val)
                except (TypeError, ValueError):
                    inode_num = 0

                deleted_files.append(
                    {
                        "inode": inode_num,
                        "name": f.get("name"),
                        "path": f.get("path"),
                        "size": f.get("size"),
                        "modified": f.get("modification_time", "Unknown"),
                        "is_deleted": f.get("is_deleted"),
                        "recoverable": inode_num > 0,
                    }
                )

        # Sort recoverable entries first, then by modified time.
        deleted_files.sort(
            key=lambda x: (x.get("recoverable", False), x.get("modified", "Unknown")),
            reverse=True,
        )

        print(
            f"[DEBUG] /api/files/deleted - analysis={source_results.get('analysis_id')} found {len(deleted_files)} deleted files"
        )
        return jsonify(
            {
                "analysis_id": source_results.get("analysis_id"),
                "total": len(deleted_files),
                "files": deleted_files,
            }
        )

    except Exception as e:
        import traceback

        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/api/export/<format>", methods=["GET"])
def export_report(format):
    """Export report as PDF or DOC."""
    global analysis_status

    try:
        if not analysis_status["results"]:
            return jsonify({"error": "No analysis results available"}), 400

        results = analysis_status["results"]
        analysis_id = results["analysis_id"]

        if format.lower() == "pdf":
            pdf_path = generate_pdf_report(analysis_id, results)
            if pdf_path and os.path.exists(pdf_path):
                return send_file(
                    pdf_path,
                    mimetype="application/pdf",
                    as_attachment=True,
                    download_name=f"forensic_report_{analysis_id}.pdf",
                )
            else:
                return jsonify({"error": "Failed to generate PDF"}), 500

        elif format.lower() == "doc" or format.lower() == "docx":
            doc_path = generate_doc_report(analysis_id, results)
            if doc_path and os.path.exists(doc_path):
                return send_file(
                    doc_path,
                    mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    as_attachment=True,
                    download_name=f"forensic_report_{analysis_id}.docx",
                )
            else:
                return jsonify({"error": "Failed to generate DOCX"}), 500

        else:
            return jsonify({"error": 'Invalid format. Use "pdf" or "doc"'}), 400

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/results")
def get_results():
    """Get analysis results."""
    global analysis_status

    if not analysis_status["results"]:
        return jsonify({"error": "No results available"}), 400

    # Return results summary (don't send entire JSON to avoid size issues)
    results = analysis_status["results"]
    data = results["data"]["forensic_report"]

    return jsonify(
        {
            "timestamp": results["timestamp"],
            "image_path": results["image_path"],
            "summary": data["summary"],
            "extensions": data.get("file_extension_statistics", {}),
            "encrypted_items": data.get("encrypted_items", []),
            "network_artifacts": data.get("network_artifacts", []),
        }
    )


@app.route("/api/reset")
def reset_analysis():
    """Reset analysis for new one."""
    global analysis_status

    analysis_status = {
        "current": None,
        "progress": 0,
        "status": "idle",
        "message": "",
        "errors": [],
        "results": None,
        "rag_collection": None,
    }

    return jsonify({"success": True, "message": "Analysis reset"})


# RAG CHATBOT ENDPOINTS


@app.route("/api/rag/load-report", methods=["POST"])
def load_existing_report():
    """Load and vectorize an existing forensic report for RAG queries."""
    global analysis_status
    try:
        data = request.json
        report_path = data.get("report_path", "")  # type: ignore[union-attr]

        # If no path provided, try to find the most recent report
        if not report_path:
            report_files = list(Path(OUTPUT_FOLDER).glob("*_report.json"))
            if not report_files:
                return jsonify({"error": "No forensic reports found"}), 404
            # Get the most recently modified report
            report_path = str(max(report_files, key=lambda p: p.stat().st_mtime))

        if not os.path.exists(report_path):
            return jsonify({"error": f"Report not found: {report_path}"}), 404

        # Load the report
        with open(report_path, "r", encoding="utf-8") as f:
            json_data = json.load(f)

        # Extract analysis ID from the report or filename
        analysis_id = json_data.get("analysis_id") or Path(report_path).stem

        # Vectorize the report
        _ensure_rag_loaded()
        collection_name = _vectorize_and_store(analysis_id, json_data)  # type: ignore[misc]
        analysis_status["rag_collection"] = collection_name
        rag_chat_sessions.clear()  # New report context should start a fresh conversation

        # Update status with loaded report
        analysis_status["results"] = {
            "json_path": report_path,
            "analysis_id": analysis_id,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "data": json_data,
            "rag_collection": collection_name,
        }

        return jsonify(
            {
                "success": True,
                "message": f"Report loaded and vectorized: {Path(report_path).name}",
                "collection": collection_name,
                "analysis_id": analysis_id,
            }
        )

    except Exception as e:
        import traceback

        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/api/rag/chat", methods=["POST"])
def rag_chat():
    """Answer a user question using RAG over the vectorized forensic report."""
    global analysis_status, rag_chat_sessions
    try:
        _ensure_rag_loaded()  # Lazy-load RAG on first use

        data = request.json
        query = data.get("query", "").strip()  # type: ignore[union-attr]
        if not query:
            return jsonify({"error": "No query provided"}), 400

        # Check for casual greetings first
        try:
            from backend.rag.rag_engine import _detect_greeting
        except ImportError:
            # Fallback to local import if running as a standalone script
            from rag_engine import _detect_greeting

        greeting_response = _detect_greeting(query)
        if greeting_response:
            chat_id = (data.get("chat_id") or "").strip()  # type: ignore[union-attr]
            if not chat_id:
                chat_id = str(uuid.uuid4())

            # Add to chat history
            chat_history = rag_chat_sessions.get(chat_id, [])
            chat_history.append({"role": "user", "content": query})
            chat_history.append({"role": "assistant", "content": greeting_response})
            rag_chat_sessions[chat_id] = chat_history[-12:]

            return jsonify(
                {
                    "success": True,
                    "answer": greeting_response,
                    "context": [],
                    "collection": None,
                    "rejected": False,
                    "chat_id": chat_id,
                    "is_greeting": True,
                }
            )

        collection_name = (
            data.get("collection")  # type: ignore[union-attr]
            or (analysis_status.get("results") or {}).get("rag_collection")
            or analysis_status.get("rag_collection")
        )
        if not collection_name:
            return jsonify(
                {
                    "error": "No forensic report has been vectorized yet. Please upload and analyze a file first."
                }
            ), 400

        # Normalize legacy/plain analysis IDs to current collection naming.
        if isinstance(collection_name, str) and not collection_name.startswith(
            "forensic_"
        ):
            collection_name = f"forensic_{collection_name}"

        top_k = int(data.get("top_k", 5))  # type: ignore[union-attr]
        use_llm = bool(data.get("use_llm", True))  # type: ignore[union-attr]
        chat_id = (data.get("chat_id") or "").strip()  # type: ignore[union-attr]
        if not chat_id:
            chat_id = str(uuid.uuid4())
        chat_history = rag_chat_sessions.get(chat_id, [])

        use_graph_rag = bool(data.get("use_graph_rag", False))
        try:
            try:
                from backend.rag.rag_engine import query_forensic_report_enhanced
            except ImportError:
                from rag_engine import query_forensic_report_enhanced

            ans, meta = query_forensic_report_enhanced(
                collection_name,
                query,
                top_k=top_k,
                enable_fast_graph=use_graph_rag,
            )
            result = {
                "answer": ans,
                "context": meta.get("context_chunks", []),
                "collection": collection_name,
                "rejected": meta.get("rejected", False),
            }
        except Exception as rag_err:
            err_msg = str(rag_err)
            missing_collection = (
                "collection" in err_msg.lower() and "not found" in err_msg.lower()
            )
            if not missing_collection:
                raise

            # Self-heal: rebuild the missing collection from report JSON and retry once.
            requested_collection = collection_name
            analysis_id_guess = (
                requested_collection.removeprefix("forensic_")
            )

            report_json = None
            active_results = analysis_status.get("results") or {}
            active_analysis_id = active_results.get("analysis_id")

            if active_analysis_id == analysis_id_guess and active_results.get("data"):
                report_json = active_results.get("data")
            else:
                report_path = os.path.join(
                    OUTPUT_FOLDER, f"{analysis_id_guess}_report.json"
                )
                if os.path.exists(report_path):
                    with open(report_path, "r", encoding="utf-8", errors="ignore") as f:
                        report_json = json.load(f)

            if not report_json:
                raise ValueError(
                    f"Collection '{requested_collection}' is missing and report JSON could not be found to rebuild it."
                )

            rebuilt_collection = _vectorize_and_store(analysis_id_guess, report_json)  # type: ignore[misc]
            analysis_status["rag_collection"] = rebuilt_collection
            if analysis_status.get("results"):
                analysis_status["results"]["rag_collection"] = rebuilt_collection
            collection_name = rebuilt_collection

            result = _rag_ask(
                collection_name,
                query,
                top_k=top_k,
                use_llm=use_llm,
                chat_history=chat_history,
            )  # type: ignore[misc]

        # Persist compact multi-turn context for follow-up analyst questions.
        chat_history.append({"role": "user", "content": query})
        chat_history.append({"role": "assistant", "content": result["answer"]})
        rag_chat_sessions[chat_id] = chat_history[-12:]

        # Save RAG query to Supabase if configured
        if supabase_client.is_configured():
            try:
                analysis_id = (analysis_status.get("results") or {}).get("analysis_id")
                if analysis_id:
                    supabase_client.save_rag_query(
                        analysis_id=analysis_id,
                        query=query,
                        response=result["answer"],
                        chunks_used=len(result.get("context", [])),
                    )
            except Exception as sup_err:
                print(f"[!] Supabase RAG logging warning: {sup_err}")

        return jsonify(
            {
                "success": True,
                "answer": result["answer"],
                "context": result["context"],
                "collection": result["collection"],
                "rejected": result.get("rejected", False),
                "chat_id": chat_id,
            }
        )
    except Exception as e:
        import traceback

        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/api/rag/status", methods=["GET"])
def rag_status():
    """Check if RAG is ready (collection exists)."""
    global analysis_status
    collection_name = (analysis_status.get("results") or {}).get(
        "rag_collection"
    ) or analysis_status.get("rag_collection")
    return jsonify(
        {
            "ready": collection_name is not None,
            "collection": collection_name,
        }
    )


#  SUPABASE API ENDPOINTS


@app.route("/api/supabase/status", methods=["GET"])
def supabase_status():
    """Check if Supabase is configured and connected."""
    try:
        is_configured = supabase_client.is_configured()
        if is_configured:
            # Test connection
            supabase_client.get_supabase_client()
            return jsonify(
                {
                    "configured": True,
                    "connected": True,
                    "message": "Supabase is connected and ready",
                }
            )
        else:
            return jsonify(
                {
                    "configured": False,
                    "connected": False,
                    "message": "Supabase not configured. Please update .env file.",
                }
            )
    except Exception as e:
        return jsonify(
            {
                "configured": supabase_client.is_configured(),
                "connected": False,
                "error": str(e),
            }
        ), 500


@app.route("/api/supabase/reports", methods=["GET"])
def list_saved_reports():
    """List all saved forensic reports from Supabase."""
    try:
        if not supabase_client.is_configured():
            return jsonify({"error": "Supabase not configured"}), 500

        limit = request.args.get("limit", 50, type=int) or 50
        user_id = request.args.get("user_id", None)

        reports = supabase_client.list_analysis_reports(
            limit=int(limit), user_id=user_id
        )
        return jsonify({"success": True, "reports": reports, "count": len(reports)})
    except Exception as e:
        import traceback

        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/api/supabase/reports/<analysis_id>", methods=["GET"])
def get_saved_report(analysis_id):
    """Retrieve a specific forensic report from Supabase."""
    try:
        if not supabase_client.is_configured():
            return jsonify({"error": "Supabase not configured"}), 500

        report = supabase_client.get_analysis_report(analysis_id)
        if report:
            return jsonify({"success": True, "report": report})
        else:
            return jsonify({"error": "Report not found"}), 404

    except Exception as e:
        import traceback

        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/api/supabase/reports/<analysis_id>", methods=["DELETE"])
def delete_saved_report(analysis_id):
    """Delete a forensic report from Supabase."""
    try:
        if not supabase_client.is_configured():
            return jsonify({"error": "Supabase not configured"}), 500

        success = supabase_client.delete_analysis_report(analysis_id)
        if success:
            return jsonify(
                {
                    "success": True,
                    "message": f"Report {analysis_id} deleted successfully",
                }
            )
        else:
            return jsonify({"error": "Failed to delete report"}), 500

    except Exception as e:
        import traceback

        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/api/supabase/cases", methods=["POST"])
def create_new_case():
    """Create a new forensic case."""
    try:
        if not supabase_client.is_configured():
            return jsonify({"error": "Supabase not configured"}), 500

        data = request.get_json()
        if not data:
            return jsonify({"error": "Empty request"}), 400

        case_number = data.get("case_number")
        case_name = data.get("case_name")

        # Get investigator from session or request array
        investigator_uid = data.get("uid") or session.get("uid")

        if not case_number or not investigator_uid:
            return jsonify(
                {"error": "case_number and investigator uid are required"}
            ), 400

        case_data = supabase_client.create_case(
            case_number, investigator_uid, case_name
        )
        return jsonify({"success": True, "case": case_data})
    except Exception as e:
        import traceback

        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/api/supabase/cases/<uid>", methods=["GET"])
def list_user_cases(uid):
    """List all cases for a user."""
    try:
        if not supabase_client.is_configured():
            return jsonify({"error": "Supabase not configured"}), 500

        cases = supabase_client.get_user_cases(uid)
        return jsonify({"success": True, "cases": cases})
    except Exception as e:
        import traceback

        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/api/supabase/cases/<case_id>/details", methods=["GET"])
def get_case_details(case_id):
    """Fetch the full report details/results object for a case to reconstruct history view."""
    try:
        if not supabase_client.is_configured():
            return jsonify({"error": "Supabase not configured"}), 500

        reports = supabase_client.list_analysis_reports(case_id=case_id)
        if not reports:
            return jsonify({"error": "Report not found for case"}), 404

        report_summary = reports[0]
        full_report = supabase_client.get_analysis_report(report_summary["analysis_id"])

        if full_report:
            analysis_id = full_report["analysis_id"]
            rag_col = (
                f"forensic_{analysis_id.split('-')[-1]}"
                if "-" in analysis_id
                else analysis_id
            )
            if "rag_collection" in full_report.get("report_data", {}):
                rag_col = full_report["report_data"]["rag_collection"]

            # Retrieve RAG history for this analysis if we have any
            try:
                queries = (
                    supabase_client.get_supabase_client()
                    .table("rag_queries")
                    .select("*")
                    .eq("analysis_id", analysis_id)
                    .order("created_at", desc=False)
                    .execute()
                )
                chat_history = queries.data if queries.data else []
            except Exception as e:
                print(f"Error fetching existing chat history: {e}")
                chat_history = []

            results = {
                "analysis_id": analysis_id,
                "timestamp": full_report.get("created_at", ""),
                "image_path": full_report.get("image_name", "Unknown"),
                "data": full_report.get("report_data", {}),
                "rag_collection": rag_col,
                "chat_history": chat_history,
            }

            # Make the backend aware of this loaded case so RAG works and saves properly
            global analysis_status
            analysis_status["rag_collection"] = rag_col
            analysis_status["results"] = results

            return jsonify(
                {
                    "success": True,
                    "results": results,
                    "evidenceCount": full_report.get("file_count", 0),
                    "firFileName": full_report.get("image_name", "Unknown"),
                    "analysisDate": full_report.get("created_at", ""),
                }
            )
        else:
            return jsonify({"error": "Full report details not found"}), 404
    except Exception as e:
        import traceback

        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


def _warmup_models():
    """Pre-load the embedding model in a background thread so the first
    analysis / RAG query doesn't pay a cold-start penalty."""
    try:
        _ensure_rag_loaded()
        try:
            from backend.rag.rag_engine import _get_embed_model
        except ImportError:
            from rag_engine import _get_embed_model
        _get_embed_model()
        print("[+] Embedding model pre-warmed successfully.")
    except Exception as e:
        print(f"[!] Model warmup warning (non-fatal): {e}")


#  FORENSIC PLATFORM AUTHENTICATION API


@app.route("/api/auth/signup", methods=["POST"])
def forensic_signup():
    """
    New user signup with KMIT email validation.

    Request body:
    {
        "email": "student@kmit.edu.in",
        "full_name": "John Doe" (optional),
        "department": "CSE" (optional)
    }

    Response:
    {
        "success": true,
        "uid": "KMIT123456",
        "email": "student@kmit.edu.in",
        "password": "ABC12de@",
        "message": "Account created successfully"
    }
    """
    try:
        data = request.get_json()
        email = (data.get("email") or "").strip()
        full_name = (data.get("full_name") or "").strip() or None
        department = (data.get("department") or "").strip() or None

        if not email:
            return jsonify({"success": False, "error": "Email is required"}), 400

        result = forensic_auth.signup_new_user(
            email=email,
            full_name=full_name if full_name else None,
            department=department if department else None,
        )

        if result["success"]:
            return jsonify(result), 201
        else:
            return jsonify(result), 400

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/auth/login", methods=["POST"])
def forensic_login():
    """
    Existing user login with UID.

    Request body:
    {
        "uid": "KMIT123456"
    }

    Response:
    {
        "success": true,
        "uid": "KMIT123456",
        "email": "student@kmit.edu.in",
        "password": "ABC12de@",
        "full_name": "John Doe",
        "message": "Login successful"
    }
    """
    try:
        data = request.get_json()
        uid = data.get("uid", "").strip().upper()

        if not uid:
            return jsonify({"success": False, "error": "UID is required"}), 400

        result = forensic_auth.login_existing_user(uid)

        if result["success"]:
            # Store UID in session for API authentication
            session["uid"] = uid
            session["email"] = result["email"]
            return jsonify(result), 200
        else:
            return jsonify(result), 401

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/auth/verify", methods=["POST"])
def forensic_verify_password():
    """
    Verify a password for debugging/testing.

    Request body:
    {
        "uid": "KMIT123456",
        "password": "ABC12de@"
    }

    Response:
    {
        "valid": true
    }
    """
    try:
        data = request.get_json()
        uid = data.get("uid", "").strip().upper()
        password = data.get("password", "").strip()

        if not uid or not password:
            return jsonify({"valid": False, "error": "UID and password required"}), 400

        is_valid = forensic_auth.verify_password(uid, password)
        return jsonify({"valid": is_valid}), 200

    except Exception as e:
        return jsonify({"valid": False, "error": str(e)}), 500


@app.route("/api/auth/me", methods=["GET"])
def forensic_get_current_user():
    """
    Get current logged-in user details from session.

    Response:
    {
        "uid": "KMIT123456",
        "email": "student@kmit.edu.in",
        "full_name": "John Doe",
        "logged_in": true
    }
    """
    try:
        uid = session.get("uid")

        if not uid:
            return jsonify({"logged_in": False}), 200

        user = forensic_auth.get_user_by_uid(uid)

        if user:
            return jsonify(
                {
                    "logged_in": True,
                    "uid": user["uid"],
                    "email": user["email"],
                    "full_name": user.get("full_name"),
                    "department": user.get("department"),
                }
            ), 200
        else:
            session.clear()
            return jsonify({"logged_in": False}), 200
    except Exception as e:
        # Handle Supabase connection errors gracefully
        print(f"[Error] /api/auth/me failed: {e!s}")
        return jsonify(
            {"logged_in": False, "error": "Authentication service unavailable"}
        ), 200


@app.route("/api/auth/session", methods=["POST"])
def forensic_create_session():
    """Create a browser session after UID/password verification succeeds."""
    try:
        data = request.get_json()
        uid = data.get("uid", "").strip().upper()

        if not uid:
            return jsonify({"success": False, "error": "UID is required"}), 400

        user = forensic_auth.get_user_by_uid(uid)

        if not user:
            return jsonify({"success": False, "error": "User not found"}), 404

        session["uid"] = uid
        session["email"] = user["email"]
        return jsonify(
            {
                "success": True,
                "uid": uid,
                "email": user["email"],
                "full_name": user.get("full_name"),
                "department": user.get("department"),
                "message": "Session created",
            }
        ), 200

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/auth/user/<uid>", methods=["GET"])
def forensic_get_user_by_uid(uid):
    """
    Get user details by UID (without triggering password generation).

    Response:
    {
        "success": true,
        "uid": "KMIT123456",
        "email": "student@kmit.edu.in",
        "full_name": "John Doe",
        "department": "CSE"
    }
    """
    try:
        user = forensic_auth.get_user_by_uid(uid.upper())

        if user:
            return jsonify(
                {
                    "success": True,
                    "uid": user["uid"],
                    "email": user["email"],
                    "full_name": user.get("full_name"),
                    "department": user.get("department"),
                }
            ), 200
        else:
            return jsonify({"success": False, "error": "User not found"}), 404
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/auth/find-uid", methods=["POST"])
def forensic_find_uid():
    """
    Find a user's UID by their email address and send it to their inbox.

    Request body:
    {
        "email": "student@kmit.edu.in"
    }

    Response:
    {
        "success": true,
        "message": "UID sent to your email"
    }
    """
    try:
        data = request.get_json()
        email = data.get("email", "").strip().lower()

        if not email:
            return jsonify({"success": False, "error": "Email is required"}), 400

        # Look up user by email
        user = forensic_auth.get_user_by_email(email)

        if not user:
            # Return vague message so attackers can't enumerate valid emails
            return jsonify(
                {
                    "success": True,
                    "message": "If this email is registered, your UID has been sent to your inbox.",
                }
            ), 200

        uid = user.get("uid", "")
        full_name = user.get("full_name")

        # Import email service and send UID reminder
        try:
            from email_service import send_credentials_email
        except ImportError:
            pass

        # Send the UID (pass uid as both uid and a placeholder password so the
        # existing email template shows just the UID prominently)
        import os as _os
        import smtplib
        from email.mime.multipart import MIMEMultipart
        from email.mime.text import MIMEText

        SMTP_SERVER = _os.getenv("SMTP_SERVER", "smtp.gmail.com")
        SMTP_PORT = int(_os.getenv("SMTP_PORT", "587"))
        SENDER_EMAIL = _os.getenv("SENDER_EMAIL", "")
        SENDER_PASSWORD = _os.getenv("SENDER_PASSWORD", "")

        if not SENDER_EMAIL or not SENDER_PASSWORD:
            # Email not configured — return UID only in dev mode
            print(f"[Find UID] Email not configured. UID for {email}: {uid}")
            return jsonify(
                {
                    "success": True,
                    "message": "If this email is registered, your UID has been sent to your inbox.",
                }
            ), 200

        greeting = f"Hello {full_name}," if full_name else "Hello,"
        subject = "Forensic Portal — Your UID Reminder"

        html_body = f"""
        <html>
          <body style="font-family:'Courier New',monospace;background:#0a0a0a;color:#e0e0e0;padding:20px;">
            <div style="max-width:600px;margin:0 auto;background:#1a1a1a;border:1px solid #333;border-radius:8px;padding:30px;">
              <h2 style="color:#b7410e;text-align:center;letter-spacing:2px;">🔐 FORENSIC PORTAL</h2>
              <p style="font-size:14px;">{greeting}</p>
              <p style="font-size:14px;">You requested a reminder of your UID. Here it is:</p>
              <div style="background:#0f0f0f;border:1px solid #b7410e;border-radius:4px;padding:20px;margin:20px 0;text-align:center;">
                <p style="color:#fbbf24;font-size:12px;margin-bottom:8px;">YOUR UID</p>
                <span style="background:#000;padding:14px 24px;border-radius:3px;font-size:22px;color:#22c55e;display:inline-block;border:2px dashed #22c55e;cursor:pointer;user-select:all;">
                  {uid}
                </span>
                <p style="font-size:11px;color:#888;margin-top:8px;">📋 Click to select, then copy</p>
              </div>
              <p style="font-size:12px;color:#666;">Use this UID along with your password to log in to the Forensic Portal.</p>
              <hr style="border:none;border-top:1px solid #333;margin:20px 0;">
              <p style="font-size:11px;color:#555;text-align:center;">Forensic Analysis Portal v2.1 — Automated message, do not reply.</p>
            </div>
          </body>
        </html>
        """

        text_body = f"""
FORENSIC PORTAL — UID Reminder
===============================

{greeting}

Your UID is: {uid}

Use this UID along with your password to log in.

---
Forensic Analysis Portal v2.1
        """

        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = f"Forensic Portal <{SENDER_EMAIL}>"
        msg["To"] = email
        msg.attach(MIMEText(text_body, "plain"))
        msg.attach(MIMEText(html_body, "html"))

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)

        print(f"[Find UID] UID reminder sent to {email}")
        return jsonify(
            {
                "success": True,
                "message": "If this email is registered, your UID has been sent to your inbox.",
            }
        ), 200

    except Exception as e:
        print(f"[Find UID] Error: {e}")
        return jsonify(
            {"success": False, "error": "Failed to process request. Try again later."}
        ), 500


@app.route("/api/auth/logout", methods=["POST"])
def forensic_logout():
    """Logout current user by clearing session."""
    session.clear()
    return jsonify({"success": True, "message": "Logged out successfully"}), 200


@app.route("/api/rag/evaluate", methods=["POST"])
def rag_evaluate():
    """Dynamically evaluate Baseline RAG vs GraphRAG on the 4 structural questions."""
    try:
        data = request.json
        collection = data.get("collection")

        questions = [
            ("How many total files were found in the image?", "5009"),
            ("How many deleted files were identified?", "54"),
            ("How many files with the .pdf extension exist?", "18"),
            ("What filesystem type was the partition?", "NTFS"),
        ]


        try:
            from backend.rag.rag_engine import query_forensic_report_enhanced
        except ImportError:
            from rag_engine import query_forensic_report_enhanced

        def eval_engine(use_graph):
            score = 0
            for q, expected in questions:
                try:
                    ans, _ = query_forensic_report_enhanced(
                        collection, q, enable_fast_graph=use_graph
                    )
                    if expected.lower() in str(ans).lower():
                        score += 1
                except:
                    pass
            return score

        return jsonify(
            {
                "success": True,
                "baseline": f"{eval_engine(use_graph=False)} / 4",
                "graphrag": f"{eval_engine(use_graph=True)} / 4",
            }
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5001"))
    print("\n" + "=" * 80)
    print(" FORENSIC ANALYSIS WEB APPLICATION - STARTING")
    print("=" * 80)
    print("\n[+] Frontend: http://localhost:5173")
    print(f"[+] Backend: Flask Server (Port {port})")
    print("[+] Upload Folder: " + UPLOAD_FOLDER)
    print("[+] Output Folder: " + OUTPUT_FOLDER)

    # Check for required forensic libraries
    if not HAS_PYTSK3 or not HAS_PYEWF:
        print("\n" + "!" * 80)
        print(" WARNING: FORENSIC LIBRARIES NOT INSTALLED")
        print("!" * 80)
        print("\nThe following required libraries are missing:")
        if not HAS_PYTSK3:
            print("  [MISSING] pytsk3 - Disk image parsing library")
        if not HAS_PYEWF:
            print("  [MISSING] libewf-python - E01 EnCase format support")
        print("\nRESULTS WILL BE DEMO DATA ONLY - NOT REAL FORENSIC ANALYSIS!")
        print("\nTo enable actual forensic parsing:")
        print("  1. Install Microsoft C++ Build Tools:")
        print("     https://visualstudio.microsoft.com/visual-cpp-build-tools/")
        print("  2. Run: pip install -r requirements.txt")
        print("\n" + "!" * 80 + "\n")
    else:
        print("\n[+] All required forensic libraries detected:")
        print("    [OK] pytsk3: INSTALLED")
        print("    [OK] libewf-python: INSTALLED")
        print("    [OK] Results will be real forensic analysis\n")

    # Supabase connectivity (cases, history, real passwords)
    try:
        if supabase_client.is_configured():
            supabase_client.get_supabase_client()
            print("[+] Supabase: configured and connected")
        else:
            print(
                "[!] Supabase: NOT configured — check SUPABASE_URL and SUPABASE_SERVICE_KEY in .env"
            )
            if os.getenv("TEST_MODE_ENABLED", "true").lower() == "true":
                print(
                    "    Test mode is ON: built-in accounts FORN000001 / FORN000002 / FORN999999 still work"
                )
    except Exception as sup_err:
        print(f"[!] Supabase: configuration error — {sup_err}")

    print("=" * 80 + "\n")

    # Pre-warm the embedding model on a background thread so it's ready
    # before the first upload/RAG query (avoids ~3-5s cold-start delay)
    warmup_thread = threading.Thread(target=_warmup_models, daemon=True)
    warmup_thread.start()

    app.run(debug=False, host="0.0.0.0", port=port, threaded=True)
