#!/usr/bin/env python3
"""
Universal E01 Ingestion Script

This script ingests ANY valid .E01 disk image (e.g., Heimvision, Jimmy Wilson)
by directly using the core backend pipeline (pytsk3/pyewf) and then vectorizing 
the output into the ChromaDB RAG engine.

Usage:
    python ingest_universal_e01.py <path_to_e01_file> <collection_name>
"""

import argparse
import json
import os
import sys

# Add project root to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

try:
    from backend.core.forensic_pipeline_advanced import AdvancedForensicAnalyzer as ForensicImageAnalyzer
    from backend.rag.rag_engine import vectorize_and_store
except ImportError as e:
    print(f"[!] Critical Import Error: {e}")
    print("Make sure you are running this from the project root and the virtual environment is activated.")
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Ingest any E01 forensic image into the RAG database.")
    parser.add_argument("image_path", help="Path to the .E01 file (e.g., sample/Jean/nps-2008-jean.E01)")
    parser.add_argument("collection_name", help="Name of the ChromaDB collection (e.g., forensic_reports)")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.image_path):
        print(f"[!] Error: The file '{args.image_path}' does not exist.")
        sys.exit(1)

    print("=" * 80)
    print(f"UNIVERSAL E01 INGESTION: {args.image_path}")
    print("=" * 80)

    # 1. Run core forensic analysis pipeline
    print(f"\n[*] Starting forensic analysis pipeline for {args.image_path}...")
    analyzer = ForensicImageAnalyzer(image_path=args.image_path, use_demo=False)
    
    # We output to the default analysis folder
    output_dir = "analysis_output"
    os.makedirs(output_dir, exist_ok=True)
    report_json_path = os.path.join(output_dir, "universal_e01_report.json")
    
    success = analyzer.run_complete_analysis(
        json_output=report_json_path,
        timeline_output=os.path.join(output_dir, "universal_e01_timeline.txt"),
        summary_output=os.path.join(output_dir, "universal_e01_summary.txt"),
        extension_output=os.path.join(output_dir, "universal_e01_extensions.txt")
    )
    
    if not success:
        print("[!] Forensic analysis failed. Ensure libewf-python is installed and the E01 is valid.")
        sys.exit(1)
        
    print(f"[+] Forensic analysis complete. Report saved to {report_json_path}")
    
    # 2. Vectorize and store in RAG
    print(f"\n[*] Reading generated report for vectorization...")
    with open(report_json_path, 'r', encoding='utf-8') as f:
        report_data = json.load(f)
        
    print(f"[*] Vectorizing and indexing corpus into ChromaDB + BM25 + Graph...")
    collection_name = vectorize_and_store(args.collection_name, report_data)
    
    print(f"\n[+] SUCCESS: Fully vectorized and indexed E01 into collection: '{collection_name}'")


if __name__ == "__main__":
    main()
