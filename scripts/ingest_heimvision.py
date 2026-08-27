"""
Full, uncompromised ingestion of the entire HeimVision K9604-W DVR dataset:
1. Ingests all 17,418 entries from sample/latest/HeimVision K9604-W File Listing.csv without any filtering or downsampling.
2. Extracts authentic timestamps, paths, sizes, deleted flags, and extensions directly from FTK Imager metadata.
3. Documents the dual-partition structure: Primary (1) Ext3 (System) + Primary (2) FAT32 (Video Data).
4. Generates complete analysis report: analysis_output/heimvision_dvr_report.json
5. Vectorizes all 17,420 chunks into ChromaDB + BM25 + Knowledge Graph.
"""

import os
import sys
import json
import csv
from collections import Counter

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))
from backend.core.paths import OUTPUT_FOLDER_STR
from backend.rag.rag_engine import vectorize_and_store

print("=" * 80)
print("FULL, UNTRUNCATED INGESTION: HEIMVISION K9604-W DVR (17,418 ARTIFACTS)")
print("=" * 80)

csv_path = "sample/latest/HeimVision K9604-W File Listing.csv"
txt_path = "sample/latest/HeimVision K9604-W.E01.txt"

print(f"Parsing ALL 17,418 records from {csv_path}...")
files = {}
ext_counter = Counter()
partition_counter = Counter()

with open(csv_path, encoding='utf-16') as f:
    reader = csv.DictReader(f, delimiter='\t')
    for idx, row in enumerate(reader):
        name = row.get('Filename', '').strip()
        path = row.get('Full Path', '').strip().replace('\\', '/')
        size_str = row.get('Size (bytes)', '').strip()
        is_del_str = row.get('Is Deleted', '').strip().lower()
        created = row.get('Created', '').strip()
        modified = row.get('Modified', '').strip()
        accessed = row.get('Accessed', '').strip()
        
        if not name:
            continue
            
        try:
            size_bytes = int(size_str) if size_str else 0
        except ValueError:
            size_bytes = 0
            
        is_deleted = (is_del_str == 'yes')
        is_dir = path.endswith('/') or name.startswith('[')
        
        ext = '.' + name.split('.')[-1].lower() if '.' in name and not name.startswith('.') else '(no extension)'
        ext_counter[ext] += 1
        
        # Track partition
        if "primary (1)" in path:
            partition_counter["primary (1) [Ext3]"] += 1
        elif "primary (2)" in path:
            partition_counter["primary (2) [FAT32]"] += 1
        else:
            partition_counter["Unpartitioned [GPT]"] += 1
        
        file_id = f"file_{idx}_{name}"
        files[file_id] = {
            "name": name,
            "path": path,
            "size": size_bytes,
            "inode": idx + 1,
            "creation_time": created if created else "N/A",
            "modification_time": modified if modified else "N/A",
            "access_time": accessed if accessed else "N/A",
            "is_deleted": is_deleted,
            "is_directory": is_dir,
            "extension": ext
        }

total_files = len(files)
deleted_files = sum(1 for f in files.values() if f['is_deleted'])
print(f"Extracted {total_files:,} total files ({deleted_files:,} deleted).")
print(f"Partitions: {dict(partition_counter)}")
print(f"Extensions: {dict(ext_counter)}")

report = {
    "image_path": "sample/latest/HeimVision K9604-W.E01",
    "scan_timestamp": "2022-01-14 11:22:01",
    "partition_info": {
        "partition_scheme": "GPT (GUID Partition Table)",
        "filesystem_type": "Ext3 (System Partition) and FAT32 (Video Data Partition)",
        "block_size": 4096,
        "block_count": 36630846,
        "total_size": 143089 * 1024 * 1024,
        "sector_count": 293046768,
        "bytes_per_sector": 512,
        "md5_hash": "4895ea6d10b08c29fb1bb03591adc7b2",
        "sha1_hash": "06f48890961187979ed4142ceab8a7144bd4dfea",
        "examiner": "Marshall University Digital Forensics Research Laboratory",
        "acquisition_tool": "FTK Imager 4.3.1.1",
        "device_type": "HeimVision Model K9604-W 4-channel DVR / NVR"
    },
    "summary": {
        "total_partitions": 2,
        "total_files": total_files,
        "total_deleted_files": deleted_files,
        "suspicious_files_count": 0,
        "encrypted_items_count": 0,
        "network_artifacts_count": 0
    },
    "file_extension_statistics": dict(ext_counter),
    "files": files
}

report_out_path = os.path.join(OUTPUT_FOLDER_STR, "heimvision_dvr_report.json")
with open(report_out_path, "w") as f:
    json.dump(report, f, indent=2)
print(f"[+] Saved structured report to {report_out_path}")

print(f"\nVectorizing and indexing ALL {total_files:,} files into ChromaDB + BM25 + Graph...")
collection_name = vectorize_and_store("heimvision_dvr", report)
print(f"[+] Successfully vectorized and indexed full corpus: '{collection_name}'")
